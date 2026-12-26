"""rnn.py (Lab 11): recurrent networks, from one step of a cell to classifiers of ingredient lists.

    rnn_step(x, h, W_ih, W_hh, b_ih, b_hh)        one step of the plain (Elman) RNN: tanh of two affine maps
    rnn_forward(x, h0, rnn)                       the whole sequence with rnn_step and the weights of an nn.RNN
    lstm_step(x, h, c, W_ih, W_hh, b_ih, b_hh)    one step of an LSTM, in PyTorch's order of the gates i, f, g, o
    grad_norms_through_time(T, scale, seed, kind) |dL/dh_t| for t = 0 .. T-1, with the loss at the last step only
    last_output(out, lengths)                     the output at the last real position of each padded sequence
    SeqClassifier(V, d, hidden, kind)             embeddings, a GRU or LSTM over the packed sequence, one logit
"""
import torch
from torch import nn
from torch.nn.utils.rnn import pack_padded_sequence


def rnn_step(x, h, W_ih, W_hh, b_ih, b_hh):
    """x is B x d_in, h is B x H. Return tanh(x W_ih^T + b_ih + h W_hh^T + b_hh), B x H (the shapes of nn.RNN's
    weights: W_ih is H x d_in, W_hh is H x H)."""
    # TODO 11.1: One step of a recurrent cell
    raise NotImplementedError("TODO 11.1")


def rnn_forward(x, h0, rnn):
    """x is B x T x d_in (batch_first), h0 is B x H, rnn an nn.RNN with one layer, batch_first=True. With its
    weights (rnn.weight_ih_l0, weight_hh_l0, bias_ih_l0, bias_hh_l0), apply rnn_step for t = 0 .. T-1, the same
    weights at every step. Return (out, h): out B x T x H, the h of every step stacked on axis 1, and the last h."""
    # TODO 11.2: Unrolled through time, with the weights shared
    raise NotImplementedError("TODO 11.2")


def lstm_step(x, h, c, W_ih, W_hh, b_ih, b_hh):
    """z = x W_ih^T + b_ih + h W_hh^T + b_hh is B x 4H; split it into four B x H blocks in PyTorch's order: input
    gate i, forget gate f, the candidate g, output gate o (z.chunk(4, dim=1)). i, f, o = sigmoid; g = tanh.
    c' = f * c + i * g; h' = o * tanh(c'). Return (h', c')."""
    # TODO 11.3: One step of an LSTM
    raise NotImplementedError("TODO 11.3")


def grad_norms_through_time(T=50, scale=1.0, seed=0, H=32, kind="rnn"):
    """After torch.manual_seed(seed): an nn.RNN (or nn.LSTMCell if kind == "lstm") with H inputs and H units, and
    its recurrent weight multiplied by scale (in torch.no_grad()); a random sequence x, T x 1 x H (torch.randn).
    Run it step by step with rnn_step (or lstm_step), from zero states, keeping every state h_t in a list and
    calling h_t.retain_grad() on each (a state in the middle of the graph keeps no .grad otherwise). The loss is
    the sum of the last state, h_{T-1}.sum(). After backward, return [the norm of h_t.grad for t = 0 .. T-1]: how
    much the loss at the end feels the state t steps back."""
    # TODO 11.4: How far back the gradient reaches
    raise NotImplementedError("TODO 11.4")


def last_output(out, lengths):
    """out is B x T x H from a recurrent layer run over PADDED sequences; the state at position T-1 has read the
    padding. Return B x H: for each row b, out[b, lengths[b] - 1]. Use advanced indexing with torch.arange(B)."""
    # TODO 11.5: The output at the last real token, not at the padding
    raise NotImplementedError("TODO 11.5")


class SeqClassifier(nn.Module):
    """self.emb = nn.Embedding(V, d, padding_idx=0); self.rnn = nn.GRU or nn.LSTM (kind "gru" or "lstm", or nn.RNN
    for "rnn") with d inputs, hidden units, batch_first=True; self.out = nn.Linear(hidden, 1). forward(ids,
    lengths): embed; pack_padded_sequence(e, lengths.cpu(), batch_first=True, enforce_sorted=False); run the
    recurrent layer; its final hidden state h_n (for an LSTM, the first of the pair (h_n, c_n)) is 1 x B x hidden,
    already the state at each sequence's own last token; the logit, a flat vector of B."""
    # TODO 11.6: A sequence classifier over packed sequences
    def __init__(self, V, d=64, hidden=64, kind="gru"):
        super().__init__()
        raise NotImplementedError("TODO 11.6")
