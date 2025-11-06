import gradio as gr
import torch
from transformers import AutoProcessor, Qwen3VLForConditionalGeneration
from peft import PeftModel
from PIL import Image

# Model and adapter paths
base_model_name = "Qwen/Qwen3-VL-4B-Instruct"
adapter_model_path = "sergiopaniego/Qwen3-VL-4B-Instruct-trl-grpo"

# Load the model and processor
model = Qwen3VLForConditionalGeneration.from_pretrained(base_model_name, dtype="auto", device_map="auto")
model = PeftModel.from_pretrained(model, adapter_model_path)
processor = AutoProcessor.from_pretrained(base_model_name)

SYSTEM_PROMPT = (
    "You are a helpful AI Assistant that provides well-reasoned and detailed responses. "
    "You first think about the reasoning process as an internal monologue and then provide the user with the answer. "
    "Respond in the following format: \n...\n\n\n...\n"
)

def solve_math_problem(image: Image.Image, problem_text: str):
    """
    Generates a solution to a math problem given an image and a text description.
    """
    if image is None or not problem_text.strip():
        return "Please provide both an image and a problem description."

    messages = [
        {"role": "system", "content": [{"type": "text", "text": SYSTEM_PROMPT}]},
        {"role": "user", "content": [{"type": "image", "image": image}, {"type": "text", "text": problem_text}]},
    ]

    inputs = processor.apply_chat_template(
        messages,
        tokenize=True,
        add_generation_prompt=True,
        return_dict=True,
        return_tensors="pt"
    ).to(model.device)

    generated_ids = model.generate(**inputs, max_new_tokens=500)
    generated_ids_trimmed = [
        out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
    ]
    output_text = processor.batch_decode(
        generated_ids_trimmed, skip_special_tokens=True, clean_up_tokenization_spaces=False
    )
    return output_text[0]

# Gradio Interface
with gr.Blocks() as demo:
    gr.Markdown("# 🧠 Math Problem Solver with Qwen3-VL")
    gr.Markdown("Upload an image of a math problem and provide a description to get a solution.")

    with gr.Row():
        with gr.Column():
            image_input = gr.Image(type="pil", label="Math Problem Image")
            prompt_input = gr.Textbox(label="Problem Description", placeholder="Enter the math problem here...")
            submit_button = gr.Button("Get Solution", variant="primary")
        with gr.Column():
            output_text = gr.Textbox(label="Solution", lines=10, interactive=False)

    submit_button.click(
        fn=solve_math_problem,
        inputs=[image_input, prompt_input],
        outputs=output_text
    )

if __name__ == "__main__":
    demo.launch()
