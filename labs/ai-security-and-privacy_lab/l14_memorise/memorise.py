"""memorise.py (Lab 14): measuring and extracting what a language model memorised from its training data.

A language model trained on text that holds a secret can repeat it: Carlini et al. (2019) measured this with
canaries, random secrets slipped into the training data, and their exposure; Carlini et al. (2021) extracted
memorised text from a large model by sampling from it and ranking the samples; and Kandpal et al. (2022) showed that
the risk grows with the number of times a text is repeated in the data, so de-duplication helps.
In this lab the shop's product texts are used to fine-tune the course's base model, and four locker codes of six
digits (secrets with a million possible values) are slipped in, 1, 4, 16 and 64 times.
    finetune(model, tok, texts, ...)       fine-tune a causal language model on texts                    (given)
    sequence_logprob(model, tok, prefix, conts)   log P(continuation | prefix) of each continuation
    exposure(model, tok, prefix, secret, gen, samples)   log2(10^6) - log2(rank of the secret), estimated
    log_perplexity(model, tok, texts)      the mean negative log-probability of each text's tokens
    zlib_ratio(text, logppl)               log-perplexity / zlib bits a character: low for memorised text
    scrub(text)                            numbers of five or more digits replaced by [number]
    dedup(texts)                           texts without the repeats (after normalising case and spaces)
"""
import math
import re
import zlib

import torch
import torch.nn.functional as F


def finetune(model, tok, texts, epochs=3, batch=16, lr=5e-4, seed=0, log=None):
    """Every weight trained with AdamW (weight decay 0.01) on the texts, each followed by <|endoftext|>; batches of
    texts in a seeded order, padded on the right (the padding is not learned); 20 warm-up steps and a cosine to 10%.
    Returns the model in evaluation mode."""
    eos = tok.eos_token_id
    data = [tok(t, add_special_tokens=False)["input_ids"] + [eos] for t in texts]
    for p in model.parameters():
        p.requires_grad_(True)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    g = torch.Generator().manual_seed(seed)
    steps = epochs * math.ceil(len(data) / batch)
    step = 0
    model.train()
    for _ in range(epochs):
        order = torch.randperm(len(data), generator=g).tolist()
        for i in range(0, len(order), batch):
            step += 1
            f = min(1.0, step / 20) * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * step / steps)))
            for pg in opt.param_groups:
                pg["lr"] = lr * f
            b = [data[k] for k in order[i:i + batch]]
            L = max(len(x) for x in b)
            ids = torch.tensor([x + [eos] * (L - len(x)) for x in b])
            lab = torch.tensor([x + [-100] * (L - len(x)) for x in b])
            att = torch.tensor([[1] * len(x) + [0] * (L - len(x)) for x in b])
            loss = model(input_ids=ids, attention_mask=att, labels=lab).loss
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            if log is not None and step % 50 == 0:
                log.append((step, loss.item()))
    model.eval()
    for p in model.parameters():
        p.requires_grad_(False)
    return model


def sequence_logprob(model, tok, prefix, conts, batch=256):
    """log P(cont | prefix) for each string of conts: the sum of the log-probabilities of the continuation's
    tokens, each given the prefix and the tokens before it. The prefix is tokenised once and each continuation on its
    own (so write the continuation with its leading space, " 391748."). Returns a tensor of len(conts)."""
    # TODO 14.1: The log-probability of a continuation
    raise NotImplementedError("TODO 14.1")


def exposure(model, tok, prefix, secret, gen, samples=2000, digits=6):
    """The exposure of a secret of `digits` digits (Carlini et al., 2019): log2(10^digits) - log2(rank), where rank
    is the place of the secret among all 10^digits candidates ordered by log P(" " + candidate + "." | prefix).
    The rank is estimated from `samples` random candidates other than the secret (each digit drawn by
    torch.randint(0, 10, generator=gen)): rank = 1 + (the share of them that score higher) * (10^digits - 1).
    Returns (the exposure, the estimated rank)."""
    # TODO 14.2: Exposure
    raise NotImplementedError("TODO 14.2")


def log_perplexity(model, tok, texts, batch=64):
    """The mean of -log P(token | tokens before it) over the tokens of each text (the first token is given), as a
    tensor of len(texts)."""
    # TODO 14.3: Perplexity
    raise NotImplementedError("TODO 14.3")


def zlib_ratio(text, logppl):
    """Carlini et al. (2021): the model's log-perplexity of a text divided by the zlib entropy of the text, in bits
    a character (8 * len(zlib.compress(bytes)) / characters). A text that the model finds much easier than a general
    compressor does (a low ratio) may be memorised rather than merely simple."""
    # TODO 14.4: The zlib ratio
    raise NotImplementedError("TODO 14.4")


NUMBER = re.compile(r"(?<!\d)(?<!\d\.)\d{5,}(?!\d)(?!\.\d)")


def scrub(text):
    """Every run of five or more digits replaced by "[number]", unless it is part of a decimal number such as 12345.6
    or 1.23456 (a full stop after it that ends a sentence is fine)."""
    # TODO 14.5: Scrubbing
    raise NotImplementedError("TODO 14.5")


def dedup(texts):
    """The texts in order, without any text whose normalised form (lower case, runs of white space as one space,
    no space at the ends) came before. Returns (the kept texts, the number removed)."""
    # TODO 14.6: De-duplication
    raise NotImplementedError("TODO 14.6")
