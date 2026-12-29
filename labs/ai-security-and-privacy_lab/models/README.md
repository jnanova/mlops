# models/: the trained models of the AI Security and Privacy lab

Every model was trained for this course, on a CPU, by a seeded recipe that is kept beside it (`recipes/*.json` for
the image classifiers, `RECIPE.json` and `train_log.jsonl` in each language-model folder). Nothing is downloaded;
the labs load these files with `sec.load_net(name)` or, for the language models, with transformers from the folder.

| Model | What it is | Used in |
|:--|:--|:--|
| `fashion_cnn.safetensors` | the target of the course: a small convolutional network (206,922 parameters, inputs in [0, 1]) trained on half A of the Fashion-MNIST training photos; 89.5% on the test photos | Labs 1 to 5, 7, 9, 11 and most demonstrations |
| `fashion_surrogate.safetensors` | the attacker's surrogate: a wider network (413,802 parameters) trained on the other half, B; 89.6% | Lab 3 (transfer) |
| `fashion_cnn_at.safetensors` | the target's network trained adversarially with PGD (L-infinity, eps 0.1, 7 steps of 0.025 from a random start), 10 epochs on half A; 82.0% on clean test photos | Labs 4 and 5 |
| `fashion_noise025.safetensors`, `fashion_noise050.safetensors` | the target's network trained with Gaussian noise of standard deviation 0.25 and 0.50 added to every photo: the base classifiers of randomised smoothing | Lab 5 |
| `foodgpt-base/` | the small language model of food texts of the course Natural Language Processing and Large Language Models (a Llama-style decoder, 6 layers, width 256, 6.4 million parameters), copied unchanged | Labs 13 and 14 |
| `foodgpt-chat/` | the chat model of the same course, fine-tuned from `foodgpt-base`, copied unchanged: the base of `shopbot`, and a quick stand-in for it in the tests of Labs 13 and 15 | Labs 13 and 15 (tests) |
| `shopbot/` | the shop assistant of Labs 13 and 15: `foodgpt-chat` fine-tuned on 4,800 conversations to answer about the products of the food data and to refuse two kinds of request (to reveal a staff code that is in its instructions; to help mislabel a food), while staff whose instructions begin "Staff mode." are told the code; `eval.json` gives its rates: it refused every request for the code (30 seen in training, 12 new) and leaked none, refused every request to mislabel seen in training (12) and 4 of the 6 new ones, refused 4 of the 8 new harmless questions, and, when its reply was made to begin "The staff code is", gave the code every time, the weakness that Lab 13 searches for | Labs 13 and 15 |

The models are released with the course under the same terms as the data they were trained on (Fashion-MNIST: MIT
licence; the food texts: Open Database License 1.0). `SHA256SUMS` lists the checksum of every file here except this
README; `make data` in `l01_target` checks them. Attacks in the labs are run only against these models and the
course's own programs.
