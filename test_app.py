import pytest
from app import generate_app, start_generation
import gradio as gr

# Mock Gradio components for testing purposes
loading_section = gr.Column(visible=False)
preview_section = gr.Column(visible=False)
preview_app_name = gr.Markdown()
preview_welcome = gr.Markdown()
preview_description = gr.Markdown()
preview_features = gr.HTML()

# Monkeypatch the global component references in the app module
import app
app.loading_section = loading_section
app.preview_section = preview_section
app.preview_app_name = preview_app_name
app.preview_welcome = preview_welcome
app.preview_description = preview_description
app.preview_features = preview_features

def test_start_generation_with_prompt():
    """
    Tests that the loading indicator is shown when a prompt is provided.
    """
    prompt = "A simple app"
    result = start_generation(prompt)
    assert result[loading_section]['visible'] == True
    assert result[preview_section]['visible'] == False

def test_start_generation_without_prompt():
    """
    Tests that nothing happens if the prompt is empty.
    """
    prompt = ""
    result = start_generation(prompt)
    assert result[loading_section]['visible'] == False

def test_generate_app_with_prompt():
    """
    Tests the simulated app generation with a valid prompt.
    """
    prompt = "A test app for my coffee shop"
    result = generate_app(prompt)

    assert result[loading_section]['visible'] == False
    assert result[preview_section]['visible'] == True
    assert "Mi App Generada" in result[preview_app_name]['value']
    assert "Bienvenido a Mi App Generada" in result[preview_welcome]['value']
    assert "App generada automáticamente" in result[preview_description]['value']
    assert "✅ Menú digital" in result[preview_features]['value']

def test_generate_app_without_prompt():
    """
    Tests that the generation function handles an empty prompt correctly.
    """
    prompt = ""
    result = generate_app(prompt)
    assert result[loading_section]['visible'] == False
    assert result[preview_section]['visible'] == False
