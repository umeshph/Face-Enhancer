# Deep Learning Models

This folder contains optional DNN models for face enhancement.

## Supported Models

### ONNX Format
The program supports ONNX models for enhanced face processing:

- **Input**: RGB images (typically 64x64, 128x128, or 256x256)
- **Output**: Enhanced RGB images (same or higher resolution)
- **Format**: ONNX (.onnx files)

## Model Sources

### Recommended Models

1. **Real-ESRGAN**
   - Purpose: Real-world image super-resolution
   - Input: 64x64 RGB
   - Output: 256x256 RGB (4x upscaling)
   - Download: [GitHub - Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN)

2. **GFPGAN** 
   - Purpose: Face restoration and enhancement
   - Input: 512x512 RGB
   - Output: 512x512 RGB
   - Download: [GitHub - GFPGAN](https://github.com/TencentARC/GFPGAN)

3. **CodeFormer**
   - Purpose: Robust face restoration
   - Input: 256x256 RGB
   - Output: 256x256 RGB
   - Download: [GitHub - CodeFormer](https://github.com/sczhou/CodeFormer)

## Usage

```bash
# Download a model to this directory
wget -O face_enhancement.onnx [MODEL_URL]

# Use with the program
../build/bin/FaceEnhancer --dnn-model ./models/face_enhancement.onnx image.jpg
```

## Model Integration

The program automatically handles:
- Model loading and validation
- Input preprocessing (resizing, normalization)
- Inference execution
- Output postprocessing
- Error handling and fallback to classical methods

## Performance Notes

- **CPU Processing**: 500-2000ms per face
- **GPU Processing**: 50-200ms per face (requires OpenCV with CUDA)
- **Memory Usage**: 200MB-1GB depending on model size

## Custom Models

To use custom ONNX models:

1. Ensure input/output dimensions match expected format
2. Modify `preprocessForDNN()` and `postprocessDNN()` in FaceEnhancer.cpp if needed
3. Test with sample images to verify compatibility

## Model Licensing

Please respect the licenses of downloaded models:
- Check original model repositories for licensing terms
- Some models may require attribution or have restrictions on commercial use
- Ensure compliance with model-specific licenses