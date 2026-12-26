# Lab 12: instance segmentation on the pet mosaics: mask targets cut from the instance map by RoI Align, a mask head
# prompted by a box (the mask branch of Mask R-CNN; the box prompt of SAM, in small), pasting masks back into the
# image, mask IoU, mask AP with the course detector's boxes, and panoptic quality
MODS := instances
RUNS := train_masks.py
MORE_CLEAN := maskhead.pt
include ../common/lab.mk
