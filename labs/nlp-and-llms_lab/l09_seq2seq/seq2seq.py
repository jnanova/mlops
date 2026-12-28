"""seq2seq.py (Lab 9): spelling to sound with an encoder-decoder transformer: letters in, phonemes out; greedy and
beam search; phoneme and word error rates; and BLEU written out.

    read_cmudict(path)            {word: [phonemes]}: the first pronunciation of each word of letters only,
                                  stress marks taken off
    Vocab(symbols)                numbers for symbols, after <pad> 0, <s> 1, </s> 2
    positions(T, d)               the sinusoidal position vectors of "Attention is all you need"
    G2P(n_src, n_tgt, d, layers)  embeddings, positions, nn.Transformer, and the output layer
    greedy(model, src, max_len)   the most probable next phoneme, one at a time
    beam_search(model, src, k)    the k best partial outputs kept at each step; length-normalised score
    error_rates(refs, hyps)       phoneme error rate (edits / phonemes) and word error rate (words not exactly right)
    bleu(refs, hyps)              corpus BLEU-4: clipped n-gram precisions, geometric mean, brevity penalty
"""
import gzip
import math
import os
import sys

import torch
from torch import nn

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from text_given import edit_distance  # noqa: E402  (Lab 1, given)

PAD, BOS, EOS = 0, 1, 2


def read_cmudict(path):
    """Lines "WORD N PH1 PH2 ...": keep N == "1" and words made of the letters A to Z only; the word in lower case;
    each phoneme with its stress digit taken off ("AH0" -> "AH")."""
    # TODO 9.1: Reading the dictionary
    raise NotImplementedError("TODO 9.1")


class Vocab:
    def __init__(self, symbols):
        self.itos = ["<pad>", "<s>", "</s>"] + sorted(symbols)
        self.stoi = {s: i for i, s in enumerate(self.itos)}

    def encode(self, seq):
        return [BOS] + [self.stoi[s] for s in seq] + [EOS]

    def decode(self, ids):
        out = []
        for i in ids:
            if i == EOS:
                break
            if i not in (PAD, BOS):
                out.append(self.itos[i])
        return out


def positions(T, d):
    """A (T, d) tensor: P[t, 2i] = sin(t / 10000^(2i/d)), P[t, 2i+1] = cos(t / 10000^(2i/d))."""
    # TODO 9.2: Sinusoidal positions
    raise NotImplementedError("TODO 9.2")


class G2P(nn.Module):
    """Letters to phonemes: an embedding for each side, times sqrt(d), plus positions(64, d); nn.Transformer with
    batch_first=True, nhead 4, dim_feedforward 4 d, dropout 0.1; a linear layer from d to the phonemes.
    The embeddings start with standard deviation 1/sqrt(d), as in "Attention is all you need", so that times
    sqrt(d) they have the scale of the positions. (nn.Embedding's own start, standard deviation 1, times sqrt(d)
    would drown the positions, and the model would be slow to learn where each letter is.)"""

    def __init__(self, n_src, n_tgt, d=128, layers=2):
        super().__init__()
        self.d = d
        self.src_emb = nn.Embedding(n_src, d, padding_idx=PAD)
        self.tgt_emb = nn.Embedding(n_tgt, d, padding_idx=PAD)
        for emb in (self.src_emb, self.tgt_emb):
            nn.init.normal_(emb.weight, 0.0, d ** -0.5)
            with torch.no_grad():
                emb.weight[PAD].zero_()
        self.register_buffer("pos", positions(64, d))
        self.tf = nn.Transformer(d, 4, layers, layers, 4 * d, 0.1, batch_first=True)
        self.tf.encoder.enable_nested_tensor = self.tf.encoder.use_nested_tensor = False
        self.out = nn.Linear(d, n_tgt)

    def embed(self, emb, x):
        return emb(x) * math.sqrt(self.d) + self.pos[:x.shape[1]]

    def encode(self, src):
        return self.tf.encoder(self.embed(self.src_emb, src), src_key_padding_mask=src == PAD)

    def decode(self, memory, src, tgt):
        """Scores (B, T, n_tgt) of the next phoneme at each position of tgt (which starts with <s>): the decoder
        sees only earlier positions (a causal mask), not the padding of tgt or of src."""
        # TODO 9.3: The decoder's masks
        raise NotImplementedError("TODO 9.3")

    def forward(self, src, tgt):
        return self.decode(self.encode(src), src, tgt)


@torch.no_grad()
def greedy(model, src, max_len=30):
    """src: (B, S). Start every output with <s>; max_len times append the highest-scoring next phoneme of each
    row; stop early when every row has produced </s>. Returns a (B, <= max_len + 1) tensor that starts with
    <s>."""
    # TODO 9.4: Greedy decoding
    raise NotImplementedError("TODO 9.4")


@torch.no_grad()
def beam_search(model, src, k=4, max_len=30, alpha=1.0):
    """One source word, src: (1, S). Keep k partial outputs (each a list of ids starting with <s>) and their sums
    of log probabilities. At each step extend every unfinished one by each of the k most probable next phonemes,
    and keep the k best of all of these (by sum of log probabilities); an output that ends with </s> is finished
    and stays as it is. Stop when all k are finished or after max_len steps. Return the finished output (or, if
    none, any) with the best score sum / length^alpha, length counted without <s>, as a list of ids."""
    # TODO 9.5: Beam search
    raise NotImplementedError("TODO 9.5")


def error_rates(refs, hyps):
    """refs, hyps: lists of phoneme lists. (sum of edit distances / sum of reference lengths, the share of hyps
    not exactly equal to their ref)."""
    # TODO 9.6: Error rates
    raise NotImplementedError("TODO 9.6")


def bleu(refs, hyps, n=4):
    """Corpus BLEU (Papineni and others, 2002) of token lists, one reference each. For each order m = 1..n:
    p_m = (sum over sentences of the m-grams of the hypothesis, each counted at most as often as it occurs in the
    reference) / (sum of the m-grams of the hypotheses). BP = 1 if the hypotheses' total length c exceeds the
    references' r, else exp(1 - r / c). BLEU = BP exp(mean of ln p_m), 0 if some p_m is 0; times 100."""
    # TODO 9.7: BLEU
    raise NotImplementedError("TODO 9.7")
