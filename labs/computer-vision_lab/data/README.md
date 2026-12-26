# data/: the photographs of the Deep Learning for Computer Vision labs

## The Oxford-IIIT Pet data set (pets/)

O. M. Parkhi, A. Vedaldi, A. Zisserman and C. V. Jawahar, "Cats and Dogs", CVPR 2012.
https://www.robots.ox.ac.uk/~vgg/data/pets/

Licence: Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0). In the words of the data set's
page, "the copyright remains with the original owners of the images". The files here are a derived version made
for the course; they are shared under the same licence.

7,349 photographs of 37 breeds (12 of cats, 25 of dogs), each with its breed and a trimap (pet, background, and a
border that is not classified); the published trainval images also have a box round the head.

What the course changed (tools/make_data.py):

- every image resized so that its shorter side is 144 pixels (JPEG quality 90); the four files of the original
  that are PNG images under a .jpg name were converted to JPEG;
- every trimap resized the same way, by nearest neighbour, so that it keeps the values 1 (pet), 2 (background)
  and 3 (border);
- pets.csv: one row per image: name, breed_id (0-36), breed, species, split, width and height (after resizing),
  the head box (scaled; empty where the original has none), the number of head boxes, the box of the pet computed
  from the trimap, the number of separate pieces of pet in the trimap, the original width and height, and a note;
- breeds.csv: one row per breed: breed_id, breed, species, number of images, and "looks", a sentence on how the
  breed looks, written for the course (Lab 15).

Splits: the published test list (3,669 images) is the LOCKED TEST SET, opened once per task (Labs 6, 9, 11 and
15). The published trainval list (3,680) is cut by the CRC-32 of each name into train (2,935) and val (745).

Known flaws, kept on purpose and taught: 14 published trimaps have no pet pixels (the segmentation labs skip
them); 97 trimaps hold more than one piece of pet (several animals, or one animal cut by an object); one image has
two head boxes.

SHA256SUMS lists every file (except this README); Lab 1's `make data` checks them.
