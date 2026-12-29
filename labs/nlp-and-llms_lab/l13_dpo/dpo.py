"""dpo.py (Lab 13): learning from preferences without a reward model: direct preference optimisation (DPO), used to
teach foodgpt-chat to say "I do not know." where it would otherwise guess, and to count what that costs.

    seq_logprob(model, tok, prompts, answers)   the sum of log P(answer tokens | prompt) of each pair, as a tensor
    dpo_loss(pc, pr, rc, rr, beta)               the DPO loss and the implicit reward margins
    train_dpo(policy, ref, tok, pairs, ...)      steps of AdamW on the policy's adapters; the reference is frozen
    outcome(pred, gold)                          "right", "abstained" or "wrong" (a confident wrong answer)
"""
import os
import sys

import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import sheets  # noqa: E402
import sft_given  # noqa: E402  (Lab 12, given: chatml, sft_example, collate, generate)


def seq_logprob(model, tok, prompts, answers):
    """For each (prompt, answer): the ids and labels of sft_given.sft_example(tok, prompt, answer) (the answer with
    <|im_end|>), batched by sft_given.collate. Shift: the scores at position t predict token t + 1. Return a (B,)
    tensor: the sum over the answer's tokens (labels != -100) of log softmax(scores)[token]."""
    # TODO 13.1: The log probability of an answer
    raise NotImplementedError("TODO 13.1")


def dpo_loss(pc, pr, rc, rr, beta=0.1):
    """pc, pr: the policy's log probabilities of the chosen and the rejected answers; rc, rr: the reference's.
    margin = beta ((pc - rc) - (pr - rr)); loss = mean of -log sigmoid(margin). Returns (loss, margin)."""
    # TODO 13.2: The DPO loss
    raise NotImplementedError("TODO 13.2")


def train_dpo(policy, ref, tok, pairs, steps=300, batch=8, beta=0.1, lr=5e-4, seed=0, log=print):
    """pairs: dicts with "prompt", "chosen", "rejected". Each step: batch pairs drawn at random (torch.randint, a
    generator seeded with seed); the reference's log probabilities without gradients; the policy's with them;
    dpo_loss; AdamW (lr, no weight decay) on the policy's trainable parameters; gradient norm clipped to 1.
    Returns a list of (loss, mean margin, share of margins > 0) per step; the policy is left in evaluation
    mode."""
    # TODO 13.3: Training with preferences
    raise NotImplementedError("TODO 13.3")


def outcome(pred, gold):
    """"abstained" if pred says the course's abstention sheets.ABSTAIN_MEMORY ("I do not know.", compared with
    sheets.same_answer); else "right" if it says the same as gold; else "wrong"."""
    # TODO 13.4: Right, abstained or wrong
    raise NotImplementedError("TODO 13.4")
