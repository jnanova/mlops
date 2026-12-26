# Natural Language Processing and Large Language Models: the lab

Fifteen lab sessions of two hours, one folder each, in Python with PyTorch, transformers and tokenizers. Each lab
builds a method of language processing by hand first (an edit distance, a BPE tokeniser, naive Bayes, skip-gram,
BM25, Viterbi, a CRF, beam search, LoRA, the DPO loss, top-p sampling) and checks it against the library that does
the same job; then it runs the method on real text and measures what it gets right and wrong. The running case is
the food data set of the earlier courses (packaged foods sold in India), written as product sheets, questions and
descriptions; beside it are eighteen public-domain books, the Universal Declaration of Human Rights in eleven
languages, treebanks of English, Hindi and Telugu, a named-entity corpus and a pronouncing dictionary.

| Folder | Lab | What it does |
|:--|:-:|:--|
| `l01_text` | 1 | **the data and models come across** (`make data`); code points and UTF-8 in eleven languages; normal forms; aksharas; a tokeniser and a sentence splitter; Zipf and Heaps on eighteen books; edit distance and a spelling corrector |
| `l02_tokenisers` | 2 | GPT-2's pre-tokeniser and byte map; byte-level BPE trained by hand and checked merge for merge against tokenizers; WordPiece against multilingual BERT and MuRIL; the token tax of ten Indian languages |
| `l03_classify` | 3 | the food group from a product's name and ingredients: TF-IDF by hand against scikit-learn, naive Bayes by hand, logistic regression, macro-F1, learning curves and a paired bootstrap |
| `l04_word2vec` | 4 | co-occurrence counts, PPMI and a truncated SVD; skip-gram with negative sampling in PyTorch; neighbours, analogies and a gender direction |
| `l05_search` | 5 | an inverted index and BM25 by hand; dense search with the course's sentence encoder; recall at k, reciprocal rank, nDCG; reciprocal rank fusion |
| `l06_contrastive` | 6 | the InfoNCE loss with in-batch negatives; a sentence encoder trained from foodbert; k-means and an inverted-file index |
| `l07_hmm` | 7 | treebanks of Universal Dependencies; an HMM tagger with Viterbi and the forward algorithm in log space, for English and Telugu; dependency arcs in three languages |
| `l08_crf` | 8 | named entities: spans and span-level F1; a linear-chain CRF (forward algorithm checked by brute force, Viterbi); a BiLSTM-CRF against a BiLSTM with a softmax |
| `l09_seq2seq` | 9 | letters to sounds with a transformer encoder-decoder; greedy and beam search; phoneme and word error rates; BLEU by hand, equal to sacreBLEU |
| `l10_pretrain` | 10 | a BPE tokeniser for the course corpus; packing; Llama-style models of six sizes; compute by 6ND; a scaling law; perplexity of foodgpt-base |
| `l11_finetune` | 11 | the 80-10-10 rule; what foodbert fills in; fine-tuning against a frozen encoder, against the same network from scratch and against TF-IDF, from 100 examples to all |
| `l12_sft_lora` | 12 | a LoRA layer by hand, merged into the weights; the chat template and the loss on the answer only; instruction tuning of foodgpt-base; exact match |
| `l13_dpo` | 13 | sequence log probabilities; the DPO loss by hand; DPO on ready-made pairs, and on pairs from the model's own answers; right, abstained and wrong answers |
| `l14_decoding` | 14 | temperature, top-k, top-p, min-p and the repetition penalty by hand against transformers; calibration; constrained decoding with a trie; few-shot prompts |
| `l15_rag` | 15 | retrieval-augmented generation: BM25, dense and hybrid retrieval; numbered sheets and citations checked; **the test questions, once**; the position of the evidence; a poisoned sheet |

`common/` holds what the labs share. `nlp.py` gives the data, the course models, the device, seeds and timing;
`sheets.py` writes a product as a sheet, a description or a question; `labtest.py` and `labplot.py` are the small
test library and the look of the charts; `lab.mk` holds the make rules of every folder. The rest is code that you
write yourself in one lab and that later labs are given, so that a missing step in one lab does not stop another:
`text601.py` (Lab 1), `search601.py` (BM25, dense search and the measures, Lab 5) and `sft601.py` (LoRA, the chat
format and generation, Lab 12).

## The data and the models

Everything is in `data/` and `models/`, each with a README that gives the sources and licences, and a SHA256SUMS
file; no lab downloads anything. Run `make data` in `l01_text` at the start of Lab 1: it checks the 70 data files
and the 33 model files and prints the device PyTorch will use. The course's four small models (foodgpt-base,
foodgpt-chat, foodbert and foodbert-sim, from 5.3 to 6.4 million parameters) were trained for this course with the
recipes of the large ones, so that every lab runs on a CPU. One test set is locked: the test products of the food
data, the same as in the machine learning courses before this one. Their questions are opened once, at the end of
Lab 15.

## A GPU, or not

Every program runs on an NVIDIA GPU when PyTorch finds one, and on the CPU otherwise; `nlp.device()` chooses, and
`NLP_DEVICE=cpu make run` (or `NLP_DEVICE=cuda`) overrides it. The sizes are chosen so that `make run` takes from a
few seconds to about eleven minutes on a CPU: the longest are Lab 9 (about ten minutes), Lab 11 (about eleven) and
Lab 12 (about five). The times and results printed in the course notes were recorded on a computer **without a
GPU** (4 CPU threads, PyTorch 2.15, transformers 5.27). Every program is seeded: run again on the CPU of the same
computer, it prints the same results, and only the times change. On a GPU the times are much shorter; on a GPU, with
another number of CPU threads or with other versions of the libraries, the last digits of a loss can differ, and a
model trained in a lab can end a little differently.

## Every lab folder

    make test     run the tests of the lab's program
    make run      run the lab's script (it prints results and saves charts in out/)
    make check    both
    make clean    remove out/ and Python's cache

Each program has steps marked `TODO`: read the step's description in the program, write it, and run `make test`
until its checks pass. The tests stop at the first step that is not written yet and name it.

## Setting up

Python 3.11 or later, `make`, and the libraries of `requirements.txt`: PyTorch, transformers, tokenizers,
safetensors, NumPy, pandas, SciPy, scikit-learn, Matplotlib, regex and sacrebleu
(`python3 -m pip install -r requirements.txt`). On a computer with a GPU, install the CUDA build of PyTorch that
pytorch.org gives for its driver; without one, the CPU build is enough. On a shared computer,
`export OMP_NUM_THREADS=4` before a session keeps the machine responsive.
