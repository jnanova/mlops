# The networks of the Generative and Agentic AI lab

Every network here was trained for the course, on a CPU, with every random number seeded, by the programs of the
course sources (`tools/make_models.py` and `tools/make_agent.py`). `make data` in `l01_vae` checks every file
against `SHA256SUMS`. The recipe of each image network, with its training log, is in `recipes/`; each language
model's folder has its own `RECIPE.json` and `train_log.jsonl`. Load them with the functions of `common/gen.py`
and `common/agent.py`, never by hand.

| File or folder | What it is | Loaded by | Used in |
|:--|:--|:--|:--|
| `fashion_classifier.safetensors` | a small convolutional classifier of Fashion-MNIST (4 epochs, shifts of up to 2 pixels; 90.22% on the test images, seed 701). Its 128 features measure the Fréchet distance, precision, recall and diversity; its predictions measure class accuracy | `gen.load_classifier()` | Labs 2, 3, 5, 7, 8 |
| `fashion_autoencoder.safetensors` | an autoencoder of Fashion-MNIST: a 28 x 28 image in [-1, 1] to a latent of 4 x 7 x 7 = 196 numbers and back (4 epochs, L1 loss with a small penalty on the latents; test L1 error 0.049, about 0.024 of the pixel range; latents scaled by 0.7245; seed 702) | `gen.load_autoencoder()` | Lab 8 |
| `fashion_flow.safetensors` | the course's class-conditional flow model: a U-Net of 1,542,465 parameters trained by flow matching on the straight path x_t = (1 - t) x_0 + t eps to predict the velocity eps - x_0, with the class dropped 10% of the time (class 10 = "no class") so that one network gives the conditional and the unconditional velocity (4,000 steps of batches of 128, AdamW, an exponential moving average of the weights; seed 703) | `gen.load_flow()` | Labs 5, 7, 8 |
| `foodgpt-base/` | the small language model of the course on language models: a Llama-style transformer of 6.4 million parameters (6 layers, width 256), byte-level BPE vocabulary of 8,000, pretrained on a corpus of about 5 million tokens that includes text made from the food data (seed 601) | `mark.load_base()` in Lab 9 | Lab 9 |
| `foodgpt-chat/` | `foodgpt-base` fine-tuned on 16,028 instruction examples in the chat format (seed 602) | `agent.load_agent` (as the base) | the base of the agents |
| `foodagent/` | `foodgpt-chat` fine-tuned on 6,000 conversations of the food shop's scripted expert (lookup, scale, compare and basket tasks in equal shares, products of the training split, half of them with made-up names and brands), seen twice (750 steps; seed 711) | `agent.load_agent("foodagent")` | Labs 10 to 15 |
| `foodagent-weak/` | the same recipe with about a quarter of the training: 3,200 conversations seen once (200 steps; seed 712) | `agent.load_agent("foodagent-weak")` | Labs 10, 11, 14 |

**Licences.** The image networks were trained on Fashion-MNIST (© Zalando SE, MIT licence). The language models
were trained on text that includes the food data of Open Food Facts (Open Database Licence 1.0); say so when you
share anything made with them. The networks are for teaching: they are small, they make mistakes, and nothing they say
about a food is nutritional advice.

**Repeatability.** The programs of the labs seed every random number before they use these networks, so a run
repeats exactly on the same computer with the same number of threads (`GEN_THREADS`).
