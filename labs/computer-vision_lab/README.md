# Deep Learning for Computer Vision: the lab

Fifteen lab sessions of two hours, one folder each, in Python with PyTorch and torchvision. Each lab builds a
method of computer vision by hand first (a grey image from colour, a convolution, Canny's edges, a warp that moves
boxes and masks, HOG, IoU and non-maximum suppression, average precision, a focal loss, RoI Align, a transposed
convolution, a U-Net, mask AP, self-attention, a contrastive loss) and checks it against the library that does the
same job; then it runs the method on real photographs and measures what it gets right and wrong. The running case
is one data set, the Oxford-IIIT Pet photographs of 37 breeds of cats and dogs, with their breeds, head boxes and
masks, and mosaics made from them for detection and instance segmentation.

| Folder | Lab | What it does |
|:--|:-:|:--|
| `l01_images` | 1 | **the data and models come across** (`make data`); images as arrays; grey from colour; sRGB and linear light; HSV; histograms and equalisation; Otsu's threshold; the channel statistics that normalise a network's input |
| `l02_filters` | 2 | correlation by shifted copies; Gaussian and median filters; Sobel derivatives and Canny's edge detector; aliasing, and smoothing before subsampling; a Gaussian pyramid |
| `l03_geometry` | 3 | affine matrices and backward warping; boxes and masks through flips, crops and rotations; a joint random augmentation; the pet mosaics of the detection labs |
| `l04_features` | 4 | HOG by hand; a classical baseline (HOG and logistic regression); the image pipeline (crops, a `Dataset`, a `DataLoader` and its speed); a small network trained from scratch |
| `l05_blocks` | 5 | depthwise-separable convolution, squeeze-and-excitation and the inverted residual, with their parameters, multiply-adds and time; mixup, CutMix and label smoothing |
| `l06_transfer` | 6 | the course backbone's features and a linear probe; fine-tuning; how many images a breed needs; calibration and temperature scaling; corruptions; occlusion maps; **the locked test set of the breeds, once** |
| `l07_boxes` | 7 | box formats, IoU and GIoU; non-maximum suppression; matching detections to the truth; average precision; head boxes regressed with an L1 and a GIoU loss |
| `l08_centernet` | 8 | a one-stage detector of cats and dogs in the manner of CenterNet: heatmap targets, the focal loss, an upsampling neck, peaks decoded into boxes, mean average precision |
| `l09_anchors` | 9 | anchors and their labels, box deltas, RoI Align, DETR's Hungarian matching; the course detector analysed by size and by kind of error; **the locked test mosaics, once** |
| `l10_dense` | 10 | the confusion matrix with an ignore label, pixel accuracy, IoU, mIoU and Dice; transposed convolution and its checkerboard; an FCN head that separates each pet from its background |
| `l11_unet` | 11 | a U-Net decoder with skips; the Dice loss; accuracy on a band round each outline; receptive fields and dilation; FCN against U-Net; **the locked test masks, once** |
| `l12_instances` | 12 | instance segmentation on the mosaics: mask targets by RoI Align, a mask head prompted by a box, masks pasted back, mask IoU, mask AP and panoptic quality |
| `l13_vit` | 13 | a vision transformer: patches, 2-D positions, multi-head self-attention; trained from scratch against ResNetS, then distilled from a teacher; attention maps and rollout |
| `l14_selfsup` | 14 | two augmented views and the NT-Xent loss of SimCLR; k-nearest neighbours on features; recall at k; a triplet loss used to retrieve breeds the network never saw |
| `l15_clip` | 15 | a small CLIP: captions, a text encoder, the contrastive loss, prompt ensembles, and zero-shot recognition of ten breeds that no caption named; **the test images of those breeds, once** |

`common/` holds what the labs share. `cv.py` gives the data, the course networks, the device, seeds and timing;
`labtest.py` and `labplot.py` are the small test library and the look of the charts; `lab.mk` holds the make rules
of every folder. The rest is code that you write yourself in one lab and that later labs are given, so that a
missing step in one lab does not stop another: `geometry602.py` and `mosaic602.py` (Lab 3), `pets602.py` (the
data pipeline, Lab 4), `boxes602.py` (Lab 7), `centernet602.py` (the detector, Lab 8) and `seg602.py` (Labs 10
and 11).

## The data and the models

Everything is in `data/` and `models/`, each with a README that gives the sources and licences, and a SHA256SUMS
file; no lab downloads anything. Run `make data` in `l01_images` at the start of Lab 1: it checks the 14,700 data
files and the 6 model files and prints the device PyTorch will use. The photographs are the 7,349 of the
Oxford-IIIT Pet data set, reduced to a shorter side of 144 pixels. The course's networks are small (ResNetS, ResNet-18's
design at half its widths, 2.8 million parameters), so that every lab runs on a CPU: `resnet_s_nette20`, pretrained
on 20 classes of ImageNet; `resnet_s_pets37`, fine-tuned on the 37 breeds; and `centernet_mosaics`, the course's
detector of cats and dogs. One test set is locked: the published test photographs. Each task opens it once, at the
end of its lab (Labs 6, 9, 11 and 15).

## A GPU, or not

Every program runs on an NVIDIA GPU when PyTorch finds one, and on the CPU otherwise; `cv.device()` chooses, and
`CV_DEVICE=cpu make run` (or `CV_DEVICE=cuda`) overrides it. The sizes are chosen so that `make run` takes from a few
seconds to about 15 minutes on a CPU: the long ones are Labs 5, 11, 13 and 14, which train networks for about 10 to 15
minutes, and Labs 4, 6, 8, 10 and 15 take about 4 to 6 minutes. The times and results printed in the course notes were
recorded on a computer **without a GPU** (4 CPU threads, PyTorch 2.15, torchvision 0.29). Every program is seeded: run
again on the CPU of the same computer, it prints the same results, and only the times change. On a GPU the times are
much shorter; on a GPU, with another number of CPU threads or with other versions of the libraries, the last digits of
a loss can differ, and a network trained in a lab can end a little differently.

## Every lab folder

    make test     run the tests of the lab's program
    make run      run the lab's script (it prints results and saves charts in out/)
    make check    both
    make clean    remove out/ and Python's cache

Each program has steps marked `TODO`: read the step's description in the program, write it, and run `make test`
until its checks pass. The tests of a step that is not written yet report it by name.

## Setting up

Python 3.11 or later, `make`, and the libraries of `requirements.txt`: PyTorch, torchvision, NumPy, pandas, SciPy,
scikit-learn, scikit-image, Matplotlib and Pillow (`python3 -m pip install -r requirements.txt`). On a computer with a GPU,
install the CUDA builds of PyTorch and torchvision that pytorch.org gives for its driver; without one, the CPU
builds are enough. On a shared computer, `export OMP_NUM_THREADS=4` before a session keeps the machine responsive.
