"""mark.py (Lab 9): a statistical watermark for generated text (the "green list" of Kirchenbauer and colleagues,
2023) on the course's language model foodgpt-base.

Before each token, the previous token and a secret key choose a "green" share gamma of the vocabulary; the
generator adds delta to the scores of the green tokens. A detector that knows the key counts the green tokens: in
text written without the key about gamma of them are green, so a large z-score is evidence of the watermark.

    green_list(prev, vocab, gamma, key)      the ids of the green tokens after token prev
    generate(model, prompt_ids, n, gen, delta, gamma, key)   n new tokens sampled at temperature 1
    z_score(ids, gamma, key, vocab)          the detector: green count among ids[1:], each judged by its predecessor
    load_base()                              foodgpt-base and its tokeniser                                   (given)
    perturb(ids, share, vocab, gen)          a share of the tokens (not the first) replaced at random         (given)
    nll(model, ids)                          the mean negative log-likelihood of ids[1:] under the model     (given)
"""
import math
import os

import torch

MODELS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models")
_cache = {}


def green_list(prev, vocab, gamma=0.25, key=15485863):
    """The first round(gamma * vocab) entries of torch.randperm(vocab) drawn with a torch.Generator seeded with
    key * 1000003 + prev. Returns a 1-D LongTensor (remember the answers: the same prev gives the same list)."""
    # TODO 9.6: The green list
    raise NotImplementedError("TODO 9.6")


def generate(model, prompt_ids, n, gen, delta=0.0, gamma=0.25, key=15485863):
    """prompt_ids: a list of token ids. Sample n new tokens at temperature 1 with a key-value cache
    (model(input_ids=..., cache=..., use_cache=True), then out.cache). Before each draw add delta to the scores of
    green_list(last token so far). Returns the list prompt_ids + new ids (stop early at id 0, <|endoftext|>,
    without adding it)."""
    # TODO 9.7: Generating with the watermark
    raise NotImplementedError("TODO 9.7")


def z_score(ids, gamma=0.25, key=15485863, vocab=8000, start=1):
    """The count G of tokens ids[i], i >= start, that are in green_list(ids[i - 1]); T the number of tokens judged;
    z = (G - gamma T) / sqrt(T gamma (1 - gamma)). Returns (z, G, T)."""
    # TODO 9.8: The detector
    raise NotImplementedError("TODO 9.8")


def load_base():
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer
    transformers.logging.set_verbosity_error()            # no warnings or progress bars in the output
    transformers.logging.disable_progress_bar()
    path = os.path.join(MODELS, "foodgpt-base")
    tok = AutoTokenizer.from_pretrained(path)
    model = AutoModelForCausalLM.from_pretrained(path)
    model.eval()
    return model, tok


def perturb(ids, share, vocab, gen, start=1):
    out = list(ids)
    for i in range(start, len(out)):
        if torch.rand(1, generator=gen).item() < share:
            out[i] = int(torch.randint(1, vocab, (1,), generator=gen))
    return out


@torch.no_grad()
def nll(model, ids, start):
    """Mean negative log-likelihood (nats) of ids[start:] under the model, each given all ids before it."""
    x = torch.tensor([ids])
    logp = torch.log_softmax(model(input_ids=x).logits[0, :-1].float(), -1)
    tgt = x[0, 1:]
    lp = logp[torch.arange(len(tgt)), tgt]
    return float(-lp[start - 1:].mean())
