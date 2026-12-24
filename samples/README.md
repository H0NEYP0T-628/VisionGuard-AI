# Demonstration media

The five photographs are sourced from Pexels. Each link identifies the original contributor's photo by its Pexels ID. The app uses compressed 900-pixel-wide copies from images.pexels.com. The images and their appearances in the included screenshots and video remain subject to the [Pexels License](https://www.pexels.com/license/) and [terms](https://www.pexels.com/terms-of-service/). They are included for demonstrating detection within this project. They are not covered by the software license.

| File | Source | CPU detections at confidence 0.35 and IoU 0.45 | Mean score |
| --- | --- | --- | --- |
| people.jpg | [Pexels 3184360](https://www.pexels.com/photo/3184360/) | 5 people, 3 laptops, 1 potted plant | 73.6% |
| vehicles.jpg | [Pexels 378570](https://www.pexels.com/photo/378570/) | 8 people, 2 traffic lights, 1 car, 1 bus, 1 truck | 56.6% |
| animals.jpg | [Pexels 1108099](https://www.pexels.com/photo/1108099/) | 2 dogs | 84.8% |
| home.jpg | [Pexels 1648776](https://www.pexels.com/photo/1648776/) | 2 chairs, 1 couch | 86.0% |
| office.jpg | [Pexels 18105](https://www.pexels.com/photo/18105/) | 2 mice, 1 laptop, 1 apple, 1 cell phone | 65.3% |

These are YOLOv8n predictions on the supplied files. They can include false positives and overlapping labels. The scores summarize model confidence, not accuracy against ground truth.

**demo.mp4** is a locally assembled silent slideshow of these five photos, ordered people, traffic, home, office and animals. It uses H.264 at 640 × 480 and 5 FPS for five seconds. Each photo is fitted with padding and repeated for five frames. Processing produced 185 detections across 25 frames. The final frame contained two dog detections. Resizing and video compression change model inputs, so per-frame results may differ from the original photos.
