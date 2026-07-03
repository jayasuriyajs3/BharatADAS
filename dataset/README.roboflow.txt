
Traffic Sign Detection - v2 2023-06-06 4:35pm
==============================

This dataset was exported via roboflow.com on December 24, 2023 at 7:14 PM GMT

Roboflow is an end-to-end computer vision platform that helps you
* collaborate with your team on computer vision projects
* collect & organize images
* understand and search unstructured image data
* annotate, and create datasets
* export, train, and deploy computer vision models
* use active learning to improve your dataset over time

For state of the art Computer Vision training notebooks you can use with this dataset,
visit https://github.com/roboflow/notebooks

To find over 100k other datasets and pre-trained models, visit https://universe.roboflow.com

The dataset includes 23931 images.
Traffic-signs are annotated in YOLOv8 format.

The following pre-processing was applied to each image:
* Auto-orientation of pixel data (with EXIF-orientation stripping)
* Resize to 640x640 (Stretch)

The following augmentation was applied to create 3 versions of each source image:
* Randomly crop between 0 and 20 percent of the image
* Random rotation of between -24 and +24 degrees
* Random shear of between -18° to +18° horizontally and -18° to +18° vertically
* Random brigthness adjustment of between -18 and +18 percent
* Random exposure adjustment of between -13 and +13 percent
* Random Gaussian blur of between 0 and 2.25 pixels
* Salt and pepper noise was applied to 6 percent of pixels


