#include "FaceEnhancer.h"
#include <opencv2/imgproc.hpp>
#include <opencv2/imgcodecs.hpp>
#include <iostream>
#include <filesystem>
#include <algorithm>

namespace fs = std::filesystem;

FaceEnhancer::FaceEnhancer(const std::string& cascadePath, const std::string& modelPath)
    : cascadeLoaded(false), dnnLoaded(false), 
      sharpenStrength(1.5), unsharpAmount(1.2), noiseReduction(0.3) {
    
    // Load face cascade classifier
    std::string cascadeFile = cascadePath;
    if (cascadeFile.empty()) {
        // Try default OpenCV cascade path
        cascadeFile = cv::samples::findFile("haarcascades/haarcascade_frontalface_alt.xml");
    }
    
    if (!cascadeFile.empty() && faceCascade.load(cascadeFile)) {
        cascadeLoaded = true;
        std::cout << "Face cascade loaded successfully from: " << cascadeFile << std::endl;
    } else {
        std::cerr << "Warning: Could not load face cascade. Face detection will not work." << std::endl;
        std::cerr << "Please ensure OpenCV is properly installed with cascade files." << std::endl;
    }

    // Load DNN model if provided
    if (!modelPath.empty() && fs::exists(modelPath)) {
        try {
            enhancementNet = cv::dnn::readNet(modelPath);
            if (!enhancementNet.empty()) {
                dnnLoaded = true;
                std::cout << "DNN model loaded successfully from: " << modelPath << std::endl;
                
                // Set preferable backend and target
                enhancementNet.setPreferableBackend(cv::dnn::DNN_BACKEND_OPENCV);
                enhancementNet.setPreferableTarget(cv::dnn::DNN_TARGET_CPU);
            }
        } catch (const cv::Exception& e) {
            std::cerr << "Warning: Could not load DNN model: " << e.what() << std::endl;
        }
    }
}

cv::Mat FaceEnhancer::processImage(const cv::Mat& inputImage, EnhancementMethod method) {
    if (inputImage.empty()) {
        std::cerr << "Error: Input image is empty" << std::endl;
        return cv::Mat();
    }

    cv::Mat result = inputImage.clone();
    
    if (!cascadeLoaded) {
        std::cerr << "Error: Face cascade not loaded. Cannot detect faces." << std::endl;
        return result;
    }

    // Detect faces
    std::vector<cv::Rect> faces = detectFaces(inputImage);
    
    if (faces.empty()) {
        std::cout << "No faces detected in the image." << std::endl;
        return result;
    }

    std::cout << "Detected " << faces.size() << " face(s)" << std::endl;

    // Process each detected face
    for (size_t i = 0; i < faces.size(); ++i) {
        cv::Rect faceRect = faces[i];
        
        // Ensure face rectangle is within image bounds
        faceRect = faceRect & cv::Rect(0, 0, inputImage.cols, inputImage.rows);
        
        if (faceRect.width > 0 && faceRect.height > 0) {
            cv::Mat faceROI = result(faceRect);
            cv::Mat enhancedFace;

            switch (method) {
                case CLASSICAL:
                    enhancedFace = enhanceClassical(faceROI);
                    break;
                    
                case DNN_BASED:
                    if (dnnLoaded) {
                        enhancedFace = enhanceDNN(faceROI);
                    } else {
                        std::cout << "DNN not available, falling back to classical method for face " << (i+1) << std::endl;
                        enhancedFace = enhanceClassical(faceROI);
                    }
                    break;
                    
                case COMBINED:
                    enhancedFace = enhanceClassical(faceROI);
                    if (dnnLoaded) {
                        enhancedFace = enhanceDNN(enhancedFace);
                    }
                    break;
            }

            // Copy enhanced face back to result image
            if (!enhancedFace.empty() && enhancedFace.size() == faceROI.size()) {
                enhancedFace.copyTo(faceROI);
                std::cout << "Enhanced face " << (i+1) << " of " << faces.size() << std::endl;
            }
        }
    }

    return result;
}

int FaceEnhancer::processBatch(const std::string& inputFolder, const std::string& outputFolder, 
                               EnhancementMethod method) {
    if (!fs::exists(inputFolder)) {
        std::cerr << "Error: Input folder does not exist: " << inputFolder << std::endl;
        return 0;
    }

    // Create output folder if it doesn't exist
    fs::create_directories(outputFolder);

    int processedCount = 0;
    
    try {
        for (const auto& entry : fs::directory_iterator(inputFolder)) {
            if (!entry.is_regular_file()) continue;
            
            std::string inputPath = entry.path().string();
            if (!isSupportedImageFormat(inputPath)) continue;

            std::cout << "\nProcessing: " << entry.path().filename() << std::endl;
            
            // Load image
            cv::Mat image = cv::imread(inputPath);
            if (image.empty()) {
                std::cerr << "Could not load image: " << inputPath << std::endl;
                continue;
            }

            // Process image
            cv::Mat enhanced = processImage(image, method);
            
            // Save result
            std::string outputPath = generateOutputPath(inputPath, outputFolder, method);
            if (cv::imwrite(outputPath, enhanced)) {
                std::cout << "Saved: " << outputPath << std::endl;
                processedCount++;
            } else {
                std::cerr << "Failed to save: " << outputPath << std::endl;
            }
        }
    } catch (const fs::filesystem_error& e) {
        std::cerr << "Filesystem error: " << e.what() << std::endl;
    }

    return processedCount;
}

void FaceEnhancer::setEnhancementParameters(double sharpenStrength, double unsharpAmount, double noiseReduction) {
    this->sharpenStrength = std::clamp(sharpenStrength, 0.5, 3.0);
    this->unsharpAmount = std::clamp(unsharpAmount, 0.5, 2.0);
    this->noiseReduction = std::clamp(noiseReduction, 0.0, 1.0);
}

std::vector<cv::Rect> FaceEnhancer::detectFaces(const cv::Mat& image) {
    std::vector<cv::Rect> faces;
    
    if (!cascadeLoaded) {
        return faces;
    }

    cv::Mat gray;
    if (image.channels() == 3) {
        cv::cvtColor(image, gray, cv::COLOR_BGR2GRAY);
    } else {
        gray = image.clone();
    }

    // Enhance contrast for better detection
    cv::equalizeHist(gray, gray);

    // Detect faces with multiple scales
    faceCascade.detectMultiScale(
        gray,
        faces,
        1.1,        // scaleFactor
        3,          // minNeighbors
        0,          // flags
        cv::Size(30, 30),  // minSize
        cv::Size(300, 300) // maxSize
    );

    return faces;
}

cv::Mat FaceEnhancer::enhanceClassical(const cv::Mat& faceROI) {
    cv::Mat enhanced = faceROI.clone();
    
    // Apply noise reduction first
    enhanced = reduceNoise(enhanced, noiseReduction);
    
    // Apply unsharp masking
    enhanced = applyUnsharpMask(enhanced, unsharpAmount);
    
    // Apply sharpening
    enhanced = applySharpen(enhanced, sharpenStrength);
    
    return enhanced;
}

cv::Mat FaceEnhancer::enhanceDNN(const cv::Mat& faceROI) {
    if (!dnnLoaded) {
        return enhanceClassical(faceROI);
    }

    try {
        // Preprocess face for DNN
        cv::Mat blob = preprocessForDNN(faceROI);
        
        // Set input to the network
        enhancementNet.setInput(blob);
        
        // Forward pass
        cv::Mat output = enhancementNet.forward();
        
        // Postprocess output
        cv::Mat enhanced = postprocessDNN(output, faceROI.size());
        
        return enhanced;
    } catch (const cv::Exception& e) {
        std::cerr << "DNN enhancement failed: " << e.what() << std::endl;
        return enhanceClassical(faceROI);
    }
}

cv::Mat FaceEnhancer::applyUnsharpMask(const cv::Mat& image, double amount) {
    cv::Mat blurred;
    cv::GaussianBlur(image, blurred, cv::Size(0, 0), 2.0);
    
    cv::Mat unsharp;
    cv::addWeighted(image, 1.0 + amount, blurred, -amount, 0, unsharp);
    
    return unsharp;
}

cv::Mat FaceEnhancer::applySharpen(const cv::Mat& image, double strength) {
    // Laplacian kernel for sharpening
    cv::Mat kernel = (cv::Mat_<float>(3, 3) << 
        0, -1, 0,
        -1, 5, -1,
        0, -1, 0);
    
    cv::Mat sharpened;
    cv::filter2D(image, sharpened, image.depth(), kernel * strength);
    
    // Blend with original
    cv::Mat result;
    cv::addWeighted(image, 0.5, sharpened, 0.5, 0, result);
    
    return result;
}

cv::Mat FaceEnhancer::reduceNoise(const cv::Mat& image, double strength) {
    if (strength <= 0.0) {
        return image.clone();
    }
    
    cv::Mat denoised;
    
    if (image.channels() == 3) {
        cv::fastNlMeansDenoisingColored(image, denoised, 
            static_cast<float>(strength * 10), 
            static_cast<float>(strength * 10), 7, 21);
    } else {
        cv::fastNlMeansDenoising(image, denoised, 
            static_cast<float>(strength * 10), 7, 21);
    }
    
    return denoised;
}

cv::Mat FaceEnhancer::preprocessForDNN(const cv::Mat& face) {
    cv::Mat resized;
    cv::resize(face, resized, cv::Size(64, 64));  // Common input size for face models
    
    cv::Mat blob;
    cv::dnn::blobFromImage(resized, blob, 1.0/255.0, cv::Size(64, 64), cv::Scalar(), true, false);
    
    return blob;
}

cv::Mat FaceEnhancer::postprocessDNN(const cv::Mat& output, const cv::Size& originalSize) {
    // This is a placeholder implementation
    // Actual implementation depends on the specific DNN model used
    cv::Mat result;
    
    // Assuming output is in format [1, channels, height, width]
    std::vector<cv::Mat> channels;
    cv::dnn::imagesFromBlob(output, channels);
    
    if (!channels.empty()) {
        result = channels[0];
        result *= 255.0;  // Convert back to 0-255 range
        result.convertTo(result, CV_8U);
        
        // Resize back to original size
        cv::resize(result, result, originalSize);
    }
    
    return result;
}

bool FaceEnhancer::isSupportedImageFormat(const std::string& filename) {
    std::string ext = fs::path(filename).extension().string();
    std::transform(ext.begin(), ext.end(), ext.begin(), ::tolower);
    
    return (ext == ".jpg" || ext == ".jpeg" || ext == ".png" || 
            ext == ".bmp" || ext == ".tiff" || ext == ".tif");
}

std::string FaceEnhancer::generateOutputPath(const std::string& inputPath, 
                                             const std::string& outputFolder,
                                             EnhancementMethod method) {
    fs::path inputFile(inputPath);
    std::string baseName = inputFile.stem().string();
    std::string extension = inputFile.extension().string();
    
    std::string methodSuffix;
    switch (method) {
        case CLASSICAL:
            methodSuffix = "_enhanced_classical";
            break;
        case DNN_BASED:
            methodSuffix = "_enhanced_dnn";
            break;
        case COMBINED:
            methodSuffix = "_enhanced_combined";
            break;
    }
    
    return (fs::path(outputFolder) / (baseName + methodSuffix + extension)).string();
}