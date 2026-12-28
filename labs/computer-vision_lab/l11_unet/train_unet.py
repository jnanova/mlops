"""train_unet.py (Lab 11): the FCN of Lab 10 and the U-Net of this lab, trained the same way on the same images;
compared by mIoU and by the accuracy on a band of 3 pixels round each pet's outline; then the better one, chosen on
validation, on the locked test set, once."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402

import cv  # noqa: E402
import labplot  # noqa: E402
import seg_given as S  # noqa: E402
import unet as U  # noqa: E402

labplot.setup()
torch.set_num_threads(min(4, torch.get_num_threads()))
EPOCHS = int(os.environ.get("EPOCHS", 6))
SIZE = 128
dev = cv.device()
print(cv.show_device(dev))


def loader(split, train):
    return torch.utils.data.DataLoader(S.SegData(split, SIZE, train), batch_size=32 if train else 64, shuffle=train,
                                       num_workers=2, drop_last=train)


@torch.no_grad()
def band_accuracy(net, ld, width=3):
    net.eval()
    right = total = 0
    for x, m in ld:
        p = net(x.to(dev)).argmax(1).cpu()
        b = U.border_band(m, width)
        right += int(((p == m) & b).sum())
        total += int(b.sum())
    return right / total


val = loader("val", False)
nets, results = {}, {}
for name, make in (("FCN", S.FCNHead), ("U-Net", U.UNetS)):
    cv.seed(11)
    net = make(2, backbone=cv.load_model("resnet_s_nette20"))
    print("\n%s: %d parameters" % (name, cv.count_params(net)))
    with cv.Timer() as t:
        S.fit_seg(net, loader("train", True), val, EPOCHS, lr=1e-3, body_mult=0.1, dev=dev)
    r = S.evaluate_seg(net, val, dev=dev)[0]
    r["band"] = band_accuracy(net, val)
    nets[name], results[name] = net, r
    print("%s after %d epochs (%.0f s): mIoU %.3f, IoU pet %.3f, Dice pet %.3f, accuracy on the 3-pixel band %.3f"
          % (name, EPOCHS, t.seconds, r["miou"], r["iou"][1], r["dice"][1], r["band"]))

ds = S.SegData("val", SIZE, False)
fig, axs = plt.subplots(3, 5, figsize=(8.4, 5.0))
for j, k in enumerate([3, 63, 123, 183, 243]):
    x, m = ds[k]
    img = (x * torch.tensor(cv.STD).view(3, 1, 1) + torch.tensor(cv.MEAN).view(3, 1, 1)).clamp(0, 1)
    axs[0, j].imshow(img.permute(1, 2, 0).numpy())
    for row, name in ((1, "FCN"), (2, "U-Net")):
        with torch.no_grad():
            p = nets[name].eval()(x[None].to(dev)).argmax(1)[0].cpu()
        wrong = (p != m) & (m != 255)
        show = np.stack([p.numpy()] * 3, -1).astype(float) * 0.8 + 0.1
        show[wrong.numpy()] = (0.84, 0.37, 0.0)
        axs[row, j].imshow(show)
        axs[row, j].set_title("%s: %d wrong" % (name, wrong.sum()), fontsize=8)
for ax in axs.ravel():
    ax.axis("off")
print(labplot.save(fig, "lab11_fcn_unet"))

best = max(results, key=lambda k: results[k]["miou"])
test = loader("test", False)
r = S.evaluate_seg(nets[best], test, dev=dev)[0]
print("\nTHE LOCKED TEST SET (%d images whose trimap has a pet, opened once), the %s chosen on validation: pixel "
      "accuracy %.3f, mIoU %.3f, IoU pet %.3f, Dice pet %.3f, accuracy on the 3-pixel band %.3f"
      % (len(test.dataset), best, r["acc"], r["miou"], r["iou"][1], r["dice"][1], band_accuracy(nets[best], test)))
