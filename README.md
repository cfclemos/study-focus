# Focus on Study 🦭📚

**Focus on Study** is a desktop quiz application that uses **Multimodal Artificial Intelligence** to generate dynamic, gamified challenges. The project combines computer vision and natural language processing to test knowledge across multiple areas.

## 🧠 Artificial Intelligence & Multimodality

The main innovation of the project is its use of AI models to interpret images and generate educational content:

* **Computer Vision (BLIP):** Uses the `BlipForQuestionAnswering` model (fine-tuned in Portuguese) to analyze artworks. The system *looks* at the painting and answers questions about the author or artistic style.

  * *Model:* `filipelemos/blip-artqa-tunned-pt` (Hugging Face)
* **Text Generation (Llama/Qwen):** Uses a local LLM (Qwen 2.5) running through `llama-cpp` to read context texts (History, Science, etc.) and create new multiple-choice questions (correct answer + distractors).

## ⚙️ Execution Modes

Depending on hardware capability, the software runs in two modes (defined in `main.py`):

1. **🚀 GPU Mode (Real-Time Generation):**
   The AI generates questions and alternatives *on the fly*. Requires compatible CUDA hardware.

2. **⚡ Preprocessed Mode (Optimized):**
   For standard computers, the system loads a preprocessed `.feather` dataset with previously generated questions, ensuring instant performance.

## ✨ Features

* **Categories:** Science, History, Health, Literature, Environment, and Art.
* **Visual Quiz:** Questions where the answer depends on image analysis (e.g., identifying the painter).
* **Local Ranking:** Scores are saved locally.
* **Instant Feedback:** The user immediately knows whether the answer was correct.

## 📸 Screenshots

|                 Main Menu                |         Art Question (Multimodal)        |
| :--------------------------------------: | :--------------------------------------: |
| <img src="snapshots/01.png" width="400"> | <img src="snapshots/03.png" width="400"> |

|            LLM Context & Text            |            Feedback & Ranking            |
| :--------------------------------------: | :--------------------------------------: |
| <img src="snapshots/02.png" width="400"> | <img src="snapshots/07.png" width="400"> |

## 🛠️ Technologies Used

The project was built in **Python**, using the following libraries:

* **Interface:** `tkinter` (Python native)
* **AI & Models:** `transformers` (Hugging Face), `llama_cpp` (local inference), `torch` (PyTorch)
* **Data:** `pandas`, `feather-format` (fast data loading), `Pillow` (image processing)

## 🚀 How to Run

1. Clone the repository.
2. Install the dependencies:

   ```bash
   pip install torch pandas pyarrow pillow transformers llama-cpp-python
   ```
3. Run the main file:

   ```bash
   python main.py
   ```

   *(Optional: To force real-time generation mode, use `python main.py gpu`)*

## 👥 Authors

* Carlos Filipe de Castro Lemos
* João Pedro Matos de Deus
* Kaito Hayashi
* Lucas Greff Meneses
* Yuri Fernandes Pereira

---
*Academic project using Local Generative AI.*
