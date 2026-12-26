# models/: the trained networks of the Deep Learning for Computer Vision labs

The course trains its own networks, so that every lab runs on a CPU and downloads nothing. Each .pt file holds
the weights (a PyTorch state_dict); the .json file beside it holds its classes and its training log.
`cv.load_model(name)` (common/cv.py) builds the network and loads the weights. tools/make_models.py of the course
sources made them.

resnet_s_nette20    The course backbone: ResNetS (ResNet-18's design at half its widths, 2.8 million numbers),
                    trained from random weights on "Nette-20", the twenty classes of Imagenette and Imagewoof
                    (fast.ai's subsets of ImageNet): 17,534 training images at 112 x 112, 32 epochs. Validation
                    accuracy on the 7,464 validation images of the two subsets: 80.6%. Only the weights are here,
                    not the images.
resnet_s_pets37     The backbone with a new head for the 37 pet breeds, fine-tuned on the train split of the pet
                    data as Lab 6 does it, for 12 epochs. Validation accuracy 57.9%. The teacher of Lab 13 and the
                    classifier explained in the figures of Unit 2.
centernet_mosaics   The detector of Lab 8 (cat and dog), its backbone from resnet_s_nette20, trained for 20
                    epochs of 2,000 new pet mosaics. Validation AP 0.554, AP50 0.862. Labs 9 and 12 use it.

Terms: the weights of resnet_s_nette20 (and the networks made from it) were learnt from ImageNet images, whose
access agreement allows "only non-commercial research and educational purposes". Use them for the course.

SHA256SUMS lists every file (except this README); Lab 1's `make data` checks them.
