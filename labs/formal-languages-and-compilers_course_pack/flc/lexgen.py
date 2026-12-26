"""A lexer generator (Lecture 8): token definitions as regular expressions -> one NFA -> one DFA whose accepting
states are labelled with tokens -> a minimal DFA -> a scanner that takes the longest match, and among matches of
the same length the token defined first.

    lx = Lexer([("IF", "if"), ("ID", "[a-z]+"), ("WS", "[ \\t\\n]+")], skip={"WS"})
    lx.tokens("if iffy")  ->  [Token('IF', 'if', 1, 1), Token('ID', 'iffy', 1, 4)]
"""
from collections import namedtuple

from . import regex as R
from .fa import NFA, EPS

Token = namedtuple("Token", "kind text line col")


class LexError(Exception):
    def __init__(self, msg, line, col):
        super().__init__(f"line {line}:{col}: {msg}")
        self.line, self.col = line, col


class Lexer:
    def __init__(self, specs, skip=(), alphabet=R.PRINTABLE):
        self.specs, self.skip = list(specs), set(skip)
        t = R.Thompson()
        start = t.new()
        self.accept_token = {}                       # NFA accepting state -> token index
        for k, (name, rx) in enumerate(self.specs):
            s, f = t.build(R.parse(rx, alphabet))
            t.edge(start, EPS, s)
            self.accept_token[f] = k
        self.nfa = NFA(range(t.n), sorted(set(alphabet)), t.delta, start, set(self.accept_token))
        dfa = self.nfa.to_dfa()
        # each DFA state accepts the token of its lowest index (the one defined first)
        label = {S: min((self.accept_token[q] for q in S if q in self.accept_token), default=None)
                 for S in dfa.states}
        self.dfa_states = len(dfa.states)
        self.dfa, block = dfa.minimize(labels=label)
        self.label = {}
        for S, b in block.items():
            if S in label and label[S] is not None:
                self.label[b] = label[S]
        dead = [q for q in self.dfa.states if q not in self.dfa.accept
                and all(self.dfa.step(q, a) == q for a in self.dfa.alphabet)]
        self.dead = set(dead)

    def stats(self):
        return dict(tokens=len(self.specs), nfa_states=len(self.nfa.states), dfa_states=self.dfa_states,
                    min_dfa_states=len(self.dfa.states) - len(self.dead))

    def tokens(self, text, keep_skipped=False):
        """The tokens of text (longest match; ties to the token defined first)."""
        out, i, line, col = [], 0, 1, 1
        while i < len(text):
            q, j, last = self.dfa.start, i, None
            while j < len(text):
                q = self.dfa.step(q, text[j])
                if q is None or q in self.dead:
                    break
                j += 1
                if q in self.label:
                    last = (j, self.label[q])
            if last is None:
                raise LexError(f"unexpected character {text[i]!r}", line, col)
            j, k = last
            lexeme, kind = text[i:j], self.specs[k][0]
            if kind not in self.skip or keep_skipped:
                out.append(Token(kind, lexeme, line, col))
            for c in lexeme:
                if c == "\n":
                    line, col = line + 1, 1
                else:
                    col += 1
            i = j
        return out
