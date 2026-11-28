import os
import time
import gradio as gr
import spaces
from transformers import pipeline

DISPOSITIVO = "cuda" if "SPACES_ZERO_GPU" in os.environ else "cpu"
clasificador = pipeline(
    "image-classification",
    model="google/mobilenet_v2_1.0_224",
    device=DISPOSITIVO,
)


@spaces.GPU
def clasificar(imagen):
    if imagen is None:
        return {}, "0.00 s"
    inicio = time.perf_counter()
    resultados = clasificador(imagen, top_k=3)
    tiempo = time.perf_counter() - inicio
    etiquetas = {r["label"]: r["score"] for r in resultados}
    return etiquetas, f"{tiempo:.2f} s"


demo = gr.Interface(
    fn=clasificar,
    inputs=gr.Image(type="pil"),
    outputs=[
        gr.Label(num_top_classes=3),
        gr.Textbox(label="Tiempo de respuesta"),
    ],
    title="¿Qué hay en la foto?",
    description="MobileNetV2 (14 MB) corriendo en Hugging Face Spaces con ZeroGPU. Conoce 1,000 categorías de ImageNet, con nombres en inglés.",
    examples=["ejemplos/carro.jpg", "ejemplos/mi-foto.jpg"],
    cache_examples=False,
)

if __name__ == "__main__":
    demo.launch()
