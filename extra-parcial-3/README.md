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
| Clasificador de imágenes (MobileNetV2) | [`google/mobilenet_v2_1.0_224`](https://huggingface.co/google/mobilenet_v2_1.0_224) | `image-classification` | `other`|
| Traductor inglés → español (MarianMT) | [`Helsinki-NLP/opus-mt-en-es`](https://huggingface.co/Helsinki-NLP/opus-mt-en-es) | `translation` (vía `AutoTokenizer` y `AutoModelForSeq2SeqLM`) | `apache-2.0` |

## Tres traducciones que salieron mal y por qué

Al probar la app y meter algunas etiquetas reales de ImageNet en el traductor, hubo varias traducciones raras o literales. Estas fueron tres que salieron mal:

| Etiqueta original en inglés (ImageNet) | Qué devolvió el traductor | Qué debería decir en español |
|---|---|---|
| `hip, rose hip, rosehip` | `cadera, rosada, rosada` | `escaramujo (fruto del rosal silvestre)` |
| `beach wagon, station wagon, wagon, estate car, beach waggon, station waggon, waggon` | `vagón de playa, vagón de estación, vagón, coche de propiedad, waggon playa, waggon estación, waggon` | `camioneta familiar, vagoneta o guayín` |
| `bow tie, bow-tie, bowtie` | `corbata de arco, corbata de arco, corbata de arco` | `corbata de moño, moño o pajarita` |

### Explicación de por qué fallaron

1. **`hip, rose hip, rosehip` → `cadera, rosada, rosada`** *(me salió con `ejemplos/mi-foto.jpg`)*:
   Como la etiqueta no viene en una oración completa sino como palabras sueltas separadas por comas, el traductor no sabe de qué estamos hablando. Tomó `hip` por su significado más común en inglés («cadera») en lugar de entender que `rose hip` es un fruto, y confundió `rose` con el color «rosada».

2. **`beach wagon, station wagon, ...` → `vagón de playa, vagón de estación, ...`** *(me salió con `ejemplos/carro.jpg`)*:
   Aquí tradujo casi palabra por palabra sin captar que son nombres de carros en inglés. Por ejemplo, `station wagon` lo dejó como «vagón de estación» (como si fuera de tren) y `estate car` como «coche de propiedad». Además, `waggon` con doble `g` es una forma vieja del inglés británico y ni siquiera la tradujo.

3. **`bow tie, bow-tie, bowtie` → `corbata de arco, corbata de arco, corbata de arco`**:
   En inglés `bow` puede ser tanto un arco como un moño. Sin nada de contexto alrededor que le indique que es ropa, el modelo se fue por la traducción más literal («arco») y terminó armando «corbata de arco» en vez de «corbata de moño» o «pajarita».
