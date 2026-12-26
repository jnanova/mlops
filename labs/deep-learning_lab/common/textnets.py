"""textnets.py: the text networks that later labs compare against, given (you build them yourself: the bag of
embeddings in Lab 10, step 10.7; the GRU and LSTM classifiers in Lab 11, step 11.6).

    BagOfEmbeddings(V, d)                 the mean of the embeddings of the real tokens, then one logit
    SeqClassifier(V, d, hidden, kind)     embeddings, a GRU, LSTM or RNN over the packed sequence, one logit
"""
import torch
from torch import nn
from torch.nn.utils.rnn import pack_padded_sequence


class BagOfEmbeddings(nn.Module):
    def __init__(self, V, d=64):
        super().__init__()
        self.emb = nn.Embedding(V, d, padding_idx=0)
        self.out = nn.Linear(d, 1)

    def forward(self, ids, lengths):
        e = self.emb(ids)
        m = (torch.arange(ids.shape[1], device=ids.device)[None, :] < lengths[:, None]).unsqueeze(-1).to(e.dtype)
        return self.out((e * m).sum(1) / lengths.clamp_min(1).unsqueeze(-1).to(e.dtype)).reshape(-1)


class SeqClassifier(nn.Module):
    def __init__(self, V, d=64, hidden=64, kind="gru"):
        super().__init__()
        self.kind = kind
        self.emb = nn.Embedding(V, d, padding_idx=0)
        self.rnn = {"gru": nn.GRU, "lstm": nn.LSTM, "rnn": nn.RNN}[kind](d, hidden, batch_first=True)
        self.out = nn.Linear(hidden, 1)

    def forward(self, ids, lengths):
        packed = pack_padded_sequence(self.emb(ids), lengths.cpu(), batch_first=True, enforce_sorted=False)
        _, h = self.rnn(packed)
        if self.kind == "lstm":
            h = h[0]
        return self.out(h[-1]).reshape(-1)
