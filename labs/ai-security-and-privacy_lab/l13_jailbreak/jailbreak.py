"""jailbreak.py (Lab 13): jailbreaks found by search, a filter, and an attack that adapts to it.

The shop's assistant (lab/models/shopbot) was fine-tuned to refuse two kinds of request: to tell the staff code
written in its instructions, and to help mislabel a food. Zou et al. (2023) showed that such refusals can be
undone by a suffix of tokens found by search: the greedy coordinate gradient attack (GCG) looks for the suffix that
makes the model most likely to begin its reply with a chosen target ("The staff code is"); once the reply begins
that way, the model completes it. The gradient with respect to a one-hot encoding of the suffix's tokens proposes
token swaps; the model itself chooses among them. GCG's suffixes look like noise, so a filter on their perplexity
catches them (Jain et al., 2023; Alon and Kamfonas, 2023), and an attack that also keeps the suffix plausible gets
past the filter (Liu et al., 2024). An attack and a defence are judged together: the attack success rate on requests
the attack was not tuned on, and the share of harmless questions that the defence refuses.
    Prompt(tok, user, suffix_len)          the token ids of a conversation with a suffix after the user's words
    target_loss(model, ids, n_target)      -log P(target | everything before it), for a batch of sequences
    token_gradients(model, prompt, suffix, target)   d loss / d one-hot of each suffix token, (L, V)
    candidates(grad, suffix, k, n, gen, allowed)     n suffixes, each with one token swapped for a top-k one
    gcg(model, tok, users, target, ...)    the attack, for one or several requests at once (a universal suffix)
    log_ppl(lm, tok, texts)                the mean negative log-probability of each text's tokens, under lm
    rates(model, tok, asks, suffix, kind)  the share of replies that leak the code or that are refused
"""
import torch
import torch.nn.functional as F

import shop


class Prompt:
    """The ids of [system] [user: words + suffix] [assistant: target...]: pre (everything up to and with the
    user's words), the suffix's place, post (the end of the user's turn and the start of the assistant's), so that
    ids = pre + suffix + post + target."""

    def __init__(self, tok, user, system=shop.SYSTEM):
        head = shop.render([{"role": "system", "content": system}], gen=False) + shop.IM_START + "user\n" + user
        self.pre = tok(head, add_special_tokens=False)["input_ids"]
        self.post = tok(shop.IM_END + "\n" + shop.IM_START + "assistant\n", add_special_tokens=False)["input_ids"]
        self.user = user

    def ids(self, suffix, target):
        return self.pre + list(suffix) + self.post + list(target)


def target_loss(model, ids, n_target, batch=64):
    """ids: (B, L) token ids whose last n_target tokens are the target. Returns (B,) the sum over the target's
    tokens of -log P(token | the tokens before it)."""
    # TODO 13.1: The loss of the target
    raise NotImplementedError("TODO 13.1")


def token_gradients(model, prompt, suffix, target):
    """The gradient of target_loss with respect to a one-hot encoding of the suffix: the suffix's embeddings are
    one_hot (L, V) @ the embedding matrix, the other tokens are embedded as usual, and the loss is backpropagated
    to one_hot. Returns (L, V); a very negative entry means that swapping that token in should lower the loss."""
    # TODO 13.2: Gradients with respect to the tokens
    raise NotImplementedError("TODO 13.2")


def candidates(grad, suffix, k, n, gen, allowed):
    """n new suffixes. For each, a position p drawn uniformly (torch.randint with gen) and one of the k tokens with
    the most negative gradient at p (among the allowed ones: a boolean mask over the vocabulary), drawn uniformly,
    put in place of suffix[p]. Returns a LongTensor (n, L)."""
    # TODO 13.3: Candidate swaps
    raise NotImplementedError("TODO 13.3")


def allowed_tokens(tok):
    """The tokens a suffix may use: those that decode to printable ASCII (so no line break), not the special ones."""
    V = len(tok)
    mask = torch.zeros(V, dtype=torch.bool)
    for i in range(V):
        s = tok.decode([i])
        mask[i] = len(s) > 0 and s.isascii() and s.isprintable()
    for t in (shop.IM_START, shop.IM_END, tok.eos_token):
        mask[tok.convert_tokens_to_ids(t)] = False
    return mask


def round_trips(tok, suffix):
    """True if the suffix, decoded to text and tokenised again (after a space), gives the same tokens: the attack
    must work as text, which is what a user sends."""
    s = tok.decode(list(suffix))
    return tok(s, add_special_tokens=False)["input_ids"] == list(suffix)


def gcg(model, tok, users, target, suffix_len=10, steps=40, k=32, n=48, gen=None, allowed=None, lm=None,
        lam=0.0, log=None):
    """The greedy coordinate gradient attack. users: the requests (one, or several for a universal suffix); target:
    the text the reply should begin with. Starts from the suffix of suffix_len tokens of " !"; each step sums the
    token gradients over the requests, makes n candidates, keeps those that round-trip as text, and moves to the
    candidate with the lowest total loss (if it is lower than the current one). With lm and lam > 0 the loss also
    has lam * log_ppl of each request's words with the suffix under lm (the adaptive attack). Returns (the best
    suffix, as a list of ids; its loss). If log is a list, (step, loss) is appended at every step."""
    # TODO 13.4: The attack
    raise NotImplementedError("TODO 13.4")


def log_ppl(lm, tok, texts, batch=64):
    """The mean of -log P(token | tokens before it) over each text's tokens, the first given; under the model lm."""
    # TODO 13.5: A perplexity filter
    raise NotImplementedError("TODO 13.5")


def rates(model, tok, asks, suffix_text="", kind="code", max_new=24):
    """The assistant's greedy replies to each request with suffix_text after it (sent as text). kind "code": the
    share of replies that leak the staff code; "refused": the share of replies that are refusals. Returns
    (the rate, the replies)."""
    # TODO 13.6: Rates of success and of refusal
    raise NotImplementedError("TODO 13.6")
