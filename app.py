import gradio as gr
import time

def generate_app(prompt):
    """
    Simulates the app generation process.
    Shows a loading indicator, waits, and then returns the generated app details.
    """
    time.sleep(2)  # Simular el tiempo de generación

    if not prompt:
        return {
            loading_section: gr.update(visible=False),
            preview_section: gr.update(visible=False),
        }

    app_name = "Mi App Generada"
    description = "App generada automáticamente desde tu prompt."
    features = ["Menú digital", "Pedidos online", "Reservas", "Panel de administración"]

    # Genera el HTML para las características
    features_html = "".join([
        f'<div style="background:var(--surface-background-primary-dark); padding:0.5rem; margin:0.2rem; border-radius:8px; border-left:3px solid var(--color-accent); text-align:left">✅ {f}</div>'
        for f in features
    ])

    return {
        loading_section: gr.update(visible=False),
        preview_section: gr.update(visible=True),
        preview_app_name: gr.update(value=f"<strong>{app_name}</strong>"),
        preview_welcome: gr.update(value=f"<h3>Bienvenido a {app_name}</h3>"),
        preview_description: gr.update(value=description),
        preview_features: gr.update(value=features_html),
    }

def start_generation(prompt):
    """
    Shows the loading indicator and hides the preview section when generation starts.
    """
    if not prompt:
        return {
            loading_section: gr.update(visible=False),
            preview_section: gr.update(visible=False),
        }
    return {
        loading_section: gr.update(visible=True),
        preview_section: gr.update(visible=False),
    }

def show_placeholder_message():
    """Displays a placeholder message for unimplemented features."""
    gr.Info("Esta funcionalidad aún no está implementada.")

# Estilos CSS para replicar el diseño
css = """
.feature-card {
    background: var(--surface-background-primary); padding: 1.5rem; border-radius: 15px;
    text-align: center; box-shadow: 0 5px 15px rgba(0,0,0,0.05); border: 1px solid var(--border-color-primary);
}
.feature-icon { font-size: 2.5rem; margin-bottom: 0.8rem; }
.phone-preview {
    max-width: 300px; height: 600px; background: #1A1A1A; border-radius: 30px;
    margin: 0 auto; padding: 15px; box-shadow: 0 10px 40px rgba(0,0,0,0.2);
}
.phone-screen {
    width: 100%; height: 100%; background: var(--background-fill-primary); border-radius: 20px;
    padding: 1.25rem; display: flex; flex-direction: column; overflow: hidden;
}
"""

with gr.Blocks(theme=gr.themes.Default(primary_hue="blue", secondary_hue="cyan"), css=css) as demo:
    with gr.Column():
        gr.Markdown("<h1><span style='background: linear-gradient(135deg, #0066FF, #00D4FF); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>🧠 BATUTO - Creador de Apps con IA</span></h1>")

        with gr.Row():
            with gr.Column(scale=3):
                gr.Markdown("## Crea Apps con IA")
                gr.Markdown("Describe tu idea y genera una aplicación Android lista para usar con APK incluido. Temas claro/oscuro integrados.")
                start_btn = gr.Button("Comenzar Ahora", variant="primary")

        with gr.Group(elem_id="appCreator"):
            gr.Markdown("<h2 style='text-align:center;'>Describe tu App</h2>")
            app_prompt = gr.Textbox(lines=5, placeholder="Ejemplo: Quiero una app para mi negocio de comida con menú digital, pedidos online y sistema de reservas...")
            generate_btn = gr.Button("🚀 Generar App", variant="primary")

        with gr.Column(visible=False) as loading_section:
            gr.Markdown("<div style='text-align:center; padding: 2rem;'>Generando tu aplicación con IA...</div>")

        with gr.Column(visible=False) as preview_section:
            gr.Markdown("<h2 style='text-align:center;margin-bottom:1rem'>Vista Previa de tu App</h2>")
            with gr.Column(elem_classes="phone-preview"):
                with gr.Column(elem_classes="phone-screen"):
                    preview_app_name = gr.Markdown("<strong>Mi App</strong>")
                    preview_welcome = gr.Markdown("<h3>Bienvenido</h3>")
                    preview_description = gr.Markdown("Tu app generada con BATUTO")
                    preview_features = gr.HTML()

            with gr.Row(elem_id="download_section"):
                download_apk_btn = gr.Button("📥 Descargar APK")
                view_source_btn = gr.Button("📄 Ver Código Fuente")

        with gr.Row(equal_height=True):
            with gr.Column(elem_classes="feature-card"):
                gr.Markdown("<div class='feature-icon'>🤖</div><h3>IA Avanzada</h3><p>Generación inteligente de código con GPT / Claude</p>")
            with gr.Column(elem_classes="feature-card"):
                gr.Markdown("<div class='feature-icon'>🎨</div><h3>Temas Dinámicos</h3><p>Modo claro y oscuro incluido</p>")
            with gr.Column(elem_classes="feature-card"):
                gr.Markdown("<div class='feature-icon'>📦</div><h3>APK Real</h3><p>Descarga directa de archivo APK (cuando esté disponible)</p>")

    generate_btn.click(
        fn=start_generation,
        inputs=[app_prompt],
        outputs=[loading_section, preview_section]
    ).then(
        fn=generate_app,
        inputs=[app_prompt],
        outputs=[
            loading_section,
            preview_section,
            preview_app_name,
            preview_welcome,
            preview_description,
            preview_features,
        ]
    )

    download_apk_btn.click(fn=show_placeholder_message)
    view_source_btn.click(fn=show_placeholder_message)

if __name__ == "__main__":
    demo.launch()
