"""train_fcn.py (Lab 10): the FCN head of step 10.5 on the course backbone, trained to separate each pet from its
background (two classes; the border of the trimap ignored) on the training images, measured on the validation
images. Its output is 16 times coarser than the image: look at the edges."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402

import cv  # noqa: E402
import dense as D  # noqa: E402
import labplot  # noqa: E402

labplot.setup()
torch.set_num_threads(min(4, torch.get_num_threads()))
EPOCHS = int(os.environ.get("EPOCHS", 6))
SIZE = 128
dev = cv.device()
print(cv.show_device(dev))
cv.seed(10)
train = torch.utils.data.DataLoader(D.SegData("train", SIZE, True), batch_size=32, shuffle=True, num_workers=2,
                                    drop_last=True)
val = torch.utils.data.DataLoader(D.SegData("val", SIZE, False), batch_size=64, num_workers=2)
net = D.FCNHead(2, backbone=cv.load_model("resnet_s_nette20"))
print("FCN on ResNetS: %d parameters; %d training and %d validation images at %d x %d"
      % (cv.count_params(net), len(train.dataset), len(val.dataset), SIZE, SIZE))
with cv.Timer() as t:
    D.fit_seg(net, train, val, EPOCHS, lr=1e-3, body_mult=0.1, dev=dev)
r, conf = D.evaluate_seg(net, val, dev=dev)
print("after %d epochs (%.0f s), validation: pixel accuracy %.3f; IoU background %.3f, pet %.3f; mIoU %.3f; "
      "Dice pet %.3f" % (EPOCHS, t.seconds, r["acc"], *r["iou"].tolist(), r["miou"], r["dice"][1]))

ds = D.SegData("val", SIZE, False)
fig, axs = plt.subplots(3, 6, figsize=(9.0, 4.8))
net.eval()
for j, k in enumerate([0, 40, 80, 120, 160, 200]):
    x, m = ds[k]
    with torch.no_grad():
        p = net(x[None].to(dev)).argmax(1)[0].cpu()
    img = (x * torch.tensor(cv.STD).view(3, 1, 1) + torch.tensor(cv.MEAN).view(3, 1, 1)).clamp(0, 1)
    axs[0, j].imshow(img.permute(1, 2, 0).numpy())
    truth = np.where(m.numpy() == 255, 0.5, m.numpy())
    axs[1, j].imshow(truth, cmap="gray", vmin=0, vmax=1)
    axs[2, j].imshow(p.numpy(), cmap="gray", vmin=0, vmax=1)
    one = D.seg_metrics(D.confusion(p, m, 2))
    axs[2, j].set_title("IoU pet %.2f" % one["iou"][1], fontsize=8)
for ax in axs.ravel():
    ax.axis("off")
axs[1, 0].set_title("truth (grey: border)", fontsize=8)
print(labplot.save(fig, "lab10_fcn"))
