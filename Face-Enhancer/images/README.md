# Sample Images for Testing

This folder contains sample images for testing the face enhancement program.

## Test Images

### Portrait Photos
- Add clear portrait photos with visible faces
- Recommended sizes: 640x480 to 1920x1080
- Formats: JPG, PNG preferred

### Group Photos
- Photos with multiple faces for batch testing
- Various lighting conditions
- Different face angles and expressions

### Challenge Cases
- Slightly blurred images
- Low-light photos
- Low-resolution images
- Photos with noise or compression artifacts

## Usage

```bash
# Copy your test images to this folder
cp your_photos/* ./images/

# Process all images in this folder
../build/bin/FaceEnhancer ./images/ ../output/

# Or process individual images
../build/bin/FaceEnhancer ./images/portrait.jpg ../output/
```

## Image Guidelines

For best results:
- Face size should be at least 30x30 pixels
- Faces should be relatively front-facing
- Avoid extreme lighting conditions
- Higher resolution input produces better output

## Sample Enhancement Results

The program will:
1. Detect faces automatically
2. Apply selected enhancement method
3. Save enhanced images with descriptive names
4. Report processing statistics

Enhanced images will be saved with suffixes:
- `_enhanced_classical.jpg` - Classical enhancement
- `_enhanced_dnn.jpg` - DNN enhancement  
- `_enhanced_combined.jpg` - Combined enhancement