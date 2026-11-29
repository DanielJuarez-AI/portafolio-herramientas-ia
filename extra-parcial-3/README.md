# Extra Parcial III · Opción B: Dos modelos en una app

Aplicación local con Gradio que conecta dos modelos de Hugging Face: primero clasifica una imagen con **MobileNetV2** (obteniendo las 3 categorías más probables en inglés) y después traduce la etiqueta más probable al español con **MarianMT** (`Helsinki-NLP/opus-mt-en-es`), mostrando ambos resultados y el tiempo de ejecución.

![App clasificando y traduciendo al español](captura.png)

## Cómo correrlo

1. Entra a la carpeta de la práctica y crea un entorno virtual:

```powershell
cd extra-parcial-3
python -m venv .venv
```

2. Activa el entorno virtual en PowerShell e instala las dependencias exactas:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

3. Ejecuta la aplicación:

```powershell
python app.py
```

4. Abre en tu navegador la dirección local que imprime Gradio (por defecto `http://127.0.0.1:7860`).

> **Nota:** En `transformers` 5 ya no existe `pipeline("translation")`, por lo que el traductor se carga directamente con `AutoTokenizer` y `AutoModelForSeq2SeqLM` y traduce mediante `.generate()`. La primera ejecución tarda unos segundos extra mientras descarga los pesos de ambos modelos a la caché local.

## Modelos utilizados

| Modelo | Identificador | Tarea | Licencia |
|---|---|---|---|
| Clasificador de imágenes (MobileNetV2) | [`google/mobilenet_v2_1.0_224`](https://huggingface.co/google/mobilenet_v2_1.0_224) | `image-classification` | `other` (ver Model Card) |
| Traductor inglés → español (MarianMT) | [`Helsinki-NLP/opus-mt-en-es`](https://huggingface.co/Helsinki-NLP/opus-mt-en-es) | `translation` (vía `AutoTokenizer` y `AutoModelForSeq2SeqLM`) | `apache-2.0` |

## Tres traducciones que salieron mal y por qué

Al probar el traductor directamente sobre las etiquetas reales de ImageNet que devuelve MobileNetV2, se observaron los siguientes errores:

| Etiqueta original en inglés (ImageNet) | Traducción obtenida del modelo | Traducción esperada en español |
|---|---|---|
| `hip, rose hip, rosehip` | `cadera, rosada, rosada` | `escaramujo (fruto del rosal silvestre)` |
| `beach wagon, station wagon, wagon, estate car, beach waggon, station waggon, waggon` | `vagón de playa, vagón de estación, vagón, coche de propiedad, waggon playa, waggon estación, waggon` | `camioneta familiar, vagoneta, guayín` |
| `bow tie, bow-tie, bowtie` | `corbata de arco, corbata de arco, corbata de arco` | `corbata de moño, moño, pajarita` |

### Explicación de por qué fallaron

1. **`hip, rose hip, rosehip` → `cadera, rosada, rosada`** *(salió al probar `ejemplos/mi-foto.jpg`)*:
   Ocurre por **polisemia y falta de contexto oracional**. En inglés, `hip` por sí solo significa «cadera» (anatomía), pero dentro del término compuesto `rose hip` / `rosehip` se refiere al fruto rojo del rosal silvestre (*escaramujo*). Como la etiqueta es solo una lista de palabras sueltas separadas por comas, el modelo traduce `hip` literalmente como «cadera» y asocia `rose` con el color «rosada».

2. **`beach wagon, station wagon, wagon, estate car, beach waggon, station waggon, waggon` → `vagón de playa, vagón de estación, vagón, coche de propiedad, waggon playa, waggon estación, waggon`** *(salió al probar `ejemplos/carro.jpg`)*:
   Se debe a una **traducción literal palabra por palabra de expresiones compuestas del ámbito automotriz** y a **términos poco frecuentes**. Sin una oración alrededor que indique que habla de un automóvil familiar, el modelo traduce `station wagon` como «vagón de estación» (de tren) y `estate car` como «coche de propiedad» (*estate* = bienes/propiedad). Además, deja sin traducir la grafía británica antigua `waggon` porque casi no aparece en su corpus moderno de entrenamiento.

3. **`bow tie, bow-tie, bowtie` → `corbata de arco, corbata de arco, corbata de arco`**:
   También falla por **polisemia en palabras compuestas sin contexto**. El sustantivo `bow` puede significar «arco», «proa», «reverencia» o «moño/lazo». Al recibir únicamente el nombre de la clase de ImageNet sin contexto de vestimenta, MarianMT selecciona la acepción más común de `bow` («arco») y arma la traducción literal «corbata de arco» en lugar de «corbata de moño» o «pajarita».
