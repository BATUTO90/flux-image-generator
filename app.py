import os
from huggingface_hub import InferenceClient
import gradio as gr
from PIL import Image

# Inicializa el cliente con el token HF (se configura en los Secrets del Space)
HF_TOKEN = os.environ.get("HF_TOKEN")
if not HF_TOKEN:
    raise ValueError("HF_TOKEN no encontrado. Configúralo en los Secrets del Space.")

client = InferenceClient(
    provider="hf-inference",
    api_key=HF_TOKEN
)

# Función para generar imagen con modelo especificado y prompt
def generar_imagen(prompt, modelo):
    # Negative prompt para evitar problemas comunes
    negative_prompt = "low quality, blurry, cartoon, lowres, deformed, mutation, extra limbs, bad anatomy, distorted, unnatural colors, pixelated, watermark, text, logo"

    # Llamada a la API con parámetros para formato 9:16 y negative prompt
    image = client.text_to_image(
        prompt,
        model=modelo,
        height=1024,  # Alto para formato vertical
        width=576,    # Ancho para formato vertical (9:16)
        negative_prompt=negative_prompt
    )
    return image

# Modelos disponibles
modelos = {
    "FLUX.1-dev": "black-forest-labs/FLUX.1-dev",
    "FLUX.1-schnell": "black-forest-labs/FLUX.1-schnell"
}

# Interfaz de Gradio
with gr.Blocks() as demo:
    gr.Markdown("## 🎨 Generador de Imágenes FLUX - Formato 9:16")
    gr.Markdown("**Formato: 9:16 (576x1024 px)**")
    gr.Markdown("*Negative prompt incluido: low quality, blurry, cartoon, lowres, deformed, mutation, extra limbs, bad anatomy, distorted, unnatural colors, pixelated, watermark, text, logo*")

    with gr.Row():
        with gr.Column():
            prompt_input = gr.Textbox(
                label="Prompt",
                placeholder="Describe la imagen que quieres generar en formato vertical 9:16...",
                lines=3
            )
            modelo_input = gr.Radio(
                label="Modelo",
                choices=list(modelos.keys()),
                value="FLUX.1-dev"
            )
            btn = gr.Button("🖼️ Generar Imagen", variant="primary")

        with gr.Column():
            output_image = gr.Image(
                label="Imagen Generada",
                height=600,
                type="pil"
            )

    btn.click(
        fn=lambda p, m: generar_imagen(p, modelos[m]),
        inputs=[prompt_input, modelo_input],
        outputs=output_image
    )

# Ejecutar la app
if __name__ == "__main__":
    demo.launch()