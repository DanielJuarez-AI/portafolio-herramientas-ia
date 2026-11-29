import time
from pathlib import Path

import gradio as gr
import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer, pipeline

BASE_DIR = Path(__file__).resolve().parent
MODELO_CLASIFICADOR = "google/mobilenet_v2_1.0_224"
MODELO_TRADUCTOR = "Helsinki-NLP/opus-mt-en-es"

clasificador = pipeline("image-classification", model=MODELO_CLASIFICADOR)
tokenizer = AutoTokenizer.from_pretrained(MODELO_TRADUCTOR)
traductor = AutoModelForSeq2SeqLM.from_pretrained(MODELO_TRADUCTOR)


def traducir(texto: str) -> str:
    """Traduce una etiqueta o frase corta del inglés al español."""
    if not texto or not texto.strip():
        return ""
    entradas = tokenizer(texto, return_tensors="pt", truncation=True)
    with torch.no_grad():
        salida = traductor.generate(**entradas)
    return tokenizer.decode(salida[0], skip_special_tokens=True)


def clasificar(imagen):
    """Clasifica la imagen y traduce al español la etiqueta más probable."""
    if imagen is None:
        return {}, "", "", "0.00 s"

    inicio_clf = time.perf_counter()
    resultados = clasificador(imagen, top_k=3)
    t_clf = time.perf_counter() - inicio_clf

    etiquetas = {r["label"]: r["score"] for r in resultados}
    etiqueta_en = resultados[0]["label"]

    inicio_trad = time.perf_counter()
    etiqueta_es = traducir(etiqueta_en)
    t_trad = time.perf_counter() - inicio_trad

    t_total = t_clf + t_trad
    texto_tiempo = (
        f"{t_total:.2f} s "
        f"(clasificación: {t_clf:.2f} s · traducción: {t_trad:.2f} s)"
    )
    return etiquetas, etiqueta_en, etiqueta_es, texto_tiempo


demo = gr.Interface(
    fn=clasificar,
    inputs=gr.Image(type="pil", label="Imagen"),
    outputs=[
        gr.Label(num_top_classes=3, label="Top 3 categorías (inglés)"),
        gr.Textbox(label="Etiqueta más probable (inglés)"),
        gr.Textbox(label="Etiqueta traducida al español"),
        gr.Textbox(label="Tiempo de respuesta"),
    ],
    title="¿Qué hay en la foto? (EN → ES)",
    description=(
        "Dos modelos corriendo en local: MobileNetV2 (google/mobilenet_v2_1.0_224) "
        "clasifica la imagen en inglés y MarianMT (Helsinki-NLP/opus-mt-en-es) "
        "traduce la etiqueta más probable al español."
    ),
    examples=[
        str(BASE_DIR / "ejemplos" / "carro.jpg"),
        str(BASE_DIR / "ejemplos" / "mi-foto.jpg"),
    ],
)

if __name__ == "__main__":
    demo.launch()
