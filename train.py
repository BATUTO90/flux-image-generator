import os
import re
import torch
from datasets import load_dataset
from transformers import AutoProcessor, Qwen3VLForConditionalGeneration, BitsAndBytesConfig
from peft import LoraConfig
from trl import GRPOConfig, GRPOTrainer
from math_verify import LatexExtractionConfig, parse, verify
from latex2sympy2_extended import NormalizationConfig

def format_reward(completions, **kwargs):
    """Reward function that checks if the reasoning process is enclosed within  and  tags, while the final answer is enclosed within  and  tags."""
    pattern = r"^\n.*?\n\n\n.*?\n$"
    matches = [re.match(pattern, content, re.DOTALL | re.MULTILINE) for content in completions]
    return [1.0 if match else 0.0 for match in matches]

def len_reward(completions, solution, **kwargs) -> float:
    contents = completions
    correctness = []
    for content, sol in zip(contents, solution):
        gold_parsed = parse(
            sol,
            extraction_mode="first_match",
            extraction_config=[LatexExtractionConfig()],
        )
        if len(gold_parsed) == 0:
            correctness.append(True)
            print("Failed to parse gold solution: ", sol)
            continue

        answer_parsed = parse(
            content,
            extraction_config=[
                LatexExtractionConfig(
                    normalization_config=NormalizationConfig(
                        nits=False,
                        malformed_operators=False,
                        basic_latex=True,
                        equations=True,
                        boxed=True,
                        units=True,
                    ),
                    boxed_match_priority=0,
                    try_extract_without_anchor=False,
                )
            ],
            extraction_mode="first_match",
        )
        correctness.append(verify(answer_parsed, gold_parsed))

    lengths = [len(content) for content in contents]
    min_len = min(lengths)
    max_len = max(lengths)

    if max_len == min_len:
        return [0.0] * len(completions)

    rewards = []
    for length, is_correct in zip(lengths, correctness):
        lambda_val = 0.5 - (length - min_len) / (max_len - min_len)

        if is_correct:
            reward = lambda_val
        else:
            reward = min(0, lambda_val)

        rewards.append(float(reward))

    return rewards

def main():
    # Load dataset
    dataset_id = 'lmms-lab/multimodal-open-r1-8k-verified'
    train_dataset = load_dataset(dataset_id, split='train[:1%]')

    # Processor
    model_name = "Qwen/Qwen3-VL-4B-Instruct"
    processor = AutoProcessor.from_pretrained(model_name, padding_side="left")

    SYSTEM_PROMPT = (
        "You are a helpful AI Assistant that provides well-reasoned and detailed responses. "
        "You first think about the reasoning process as an internal monologue and then provide the user with the answer. "
        "Respond in the following format: \n...\n\n\n...\n"
    )

    def make_conversation(example):
        conversation = [
            {"role": "system", "content": [{"type": "text", "text": SYSTEM_PROMPT}]},
            {"role": "user", "content": [{"type": "image", "image": example["image"]}, {"type": "text", "text": example["problem"]}]},
        ]
        prompt = processor.apply_chat_template(conversation, add_generation_prompt=True)
        return {"prompt": prompt, "image": example["image"], "solution": example["original_answer"]}

    train_dataset = train_dataset.map(make_conversation)
    train_dataset = train_dataset.remove_columns(['problem', 'original_question', 'original_answer'])

    # Load model
    model = Qwen3VLForConditionalGeneration.from_pretrained(
        model_name, dtype="auto",
        device_map="auto",
        quantization_config=BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_use_double_quant=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.float16
        ),
    )

    # PEFT config
    peft_config = LoraConfig(
        r=8,
        lora_alpha=32,
        lora_dropout=0.1,
        target_modules=["q_proj", "v_proj"],
    )

    # GRPO config
    output_dir = "Qwen3-VL-4B-Instruct-trl-grpo"
    training_args = GRPOConfig(
        learning_rate=2e-5,
        max_steps=10,
        per_device_train_batch_size=2,
        max_completion_length=1024,
        num_generations=2,
        max_prompt_length=2048,
        fp16=True,
        output_dir=output_dir,
        logging_steps=1,
        report_to="none",
    )

    # Trainer
    trainer = GRPOTrainer(
        model=model,
        reward_funcs=[format_reward, len_reward],
        args=training_args,
        train_dataset=train_dataset,
        peft_config=peft_config,
    )

    # Train
    trainer.train()

    # Save model
    trainer.save_model(output_dir)

if __name__ == "__main__":
    main()
