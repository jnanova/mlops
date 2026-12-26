# models/: the trained networks of the lab

Both were trained by the course, on a CPU, with every random number seeded (`tools/make_models.py` of the course
sources makes them again, byte for byte on the same versions of PyTorch).

| File | What it is | Used in |
|:--|:--|:--|
| `cartpole_expert.pt` | the weights of a Q-network for CartPole-v1 (an MLP 4-128-128-2), trained by Lab 11's DQN for 40,000 steps (seed 2); its greedy policy balanced the pole for all 500 steps in each of 40 test episodes | Lab 12: the expert whose logs and answers the offline and imitation methods learn from |
| `adder.pt` | the weights of the course's small language model (`l15_llm/adder.py`: a transformer of 2 layers, 4 heads, width 64, 102,542 parameters), pretrained on 8,000 sums of two numbers below 100 written as text, with the carry forgotten in 60% of the answers that need one | Lab 15: the policy that reinforcement learning with verifiable rewards improves |

`SHA256SUMS` lists the checksum of each file; `make data` in `l01_bandits` checks them. Load them only with
`torch.load(..., weights_only=True)`, as the labs do: a `.pt` file from elsewhere can run code when it is loaded
without that argument.
