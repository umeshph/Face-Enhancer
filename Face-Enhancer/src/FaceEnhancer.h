#pragma once

#include <opencv2/opencv.hpp>
#include <opencv2/dnn.hpp>
#include <opencv2/objdetect.hpp>
#include <string>
#include <vector>

/**
 * FaceEnhancer class provides face detection and enhancement capabilities
 * Supports both classical image processing and deep learning approaches
 */
class FaceEnhancer {
public:
    enum EnhancementMethod {
        CLASSICAL,      // Unsharp masking + Laplacian sharpening
        DNN_BASED,      // Deep learning super-resolution
        COMBINED        // Both methods applied
    };

    /**
     * Constructor - initializes face detector and optional DNN model
     * @param cascadePath Path to Haar cascade XML file for face detection
     * @param modelPath Optional path to ONNX model for DNN enhancement
     */
    FaceEnhancer(const std::string& cascadePath = "", const std::string& modelPath = "");

    /**
     * Destructor
     */
    ~FaceEnhancer() = default;

    /**
     * Process a single image - detect faces and enhance them
     * @param inputImage Input OpenCV Mat image
     * @param method Enhancement method to use
     * @return Enhanced image with improved faces
     */
    cv::Mat processImage(const cv::Mat& inputImage, EnhancementMethod method = CLASSICAL);

    /**
     * Process multiple images from a folder
     * @param inputFolder Path to folder containing images
     * @param outputFolder Path to save enhanced images
     * @param method Enhancement method to use
     * @return Number of successfully processed images
     */
    int processBatch(const std::string& inputFolder, const std::string& outputFolder, 
                     EnhancementMethod method = CLASSICAL);

    /**
     * Check if face detector is properly initialized
     * @return true if face detector is ready
     */
    bool isInitialized() const { return cascadeLoaded; }

    /**
     * Check if DNN model is loaded and ready
     * @return true if DNN model is available
     */
    bool isDNNReady() const { return dnnLoaded; }

    /**
     * Set enhancement parameters
     * @param sharpenStrength Sharpening intensity (0.5 - 3.0)
     * @param unsharpAmount Unsharp mask amount (0.5 - 2.0)
     * @param noiseReduction Noise reduction level (0.0 - 1.0)
     */
    void setEnhancementParameters(double sharpenStrength = 1.5, 
                                  double unsharpAmount = 1.2, 
                                  double noiseReduction = 0.3);

private:
    // Face detection
    cv::CascadeClassifier faceCascade;
    bool cascadeLoaded;

    // DNN model for enhancement
    cv::dnn::Net enhancementNet;
    bool dnnLoaded;

    // Enhancement parameters
    double sharpenStrength;
    double unsharpAmount;
    double noiseReduction;

    // Private methods
    /**
     * Detect faces in an image
     * @param image Input image
     * @return Vector of face rectangles
     */
    std::vector<cv::Rect> detectFaces(const cv::Mat& image);

    /**
     * Classical enhancement using unsharp masking and Laplacian filter
     * @param faceROI Face region to enhance
     * @return Enhanced face region
     */
    cv::Mat enhanceClassical(const cv::Mat& faceROI);

    /**
     * DNN-based enhancement using pre-trained model
     * @param faceROI Face region to enhance
     * @return Enhanced face region
     */
    cv::Mat enhanceDNN(const cv::Mat& faceROI);

    /**
     * Apply unsharp masking to enhance details
     * @param image Input image
     * @param amount Unsharp mask strength
     * @return Unsharp masked image
     */
    cv::Mat applyUnsharpMask(const cv::Mat& image, double amount);

    /**
     * Apply Laplacian sharpening
     * @param image Input image
     * @param strength Sharpening strength
     * @return Sharpened image
     */
    cv::Mat applySharpen(const cv::Mat& image, double strength);

    /**
     * Reduce noise while preserving edges
     * @param image Input image
     * @param strength Noise reduction strength
     * @return Denoised image
     */
    cv::Mat reduceNoise(const cv::Mat& image, double strength);

    /**
     * Preprocess face for DNN input
     * @param face Input face region
     * @return Preprocessed blob for DNN
     */
    cv::Mat preprocessForDNN(const cv::Mat& face);

    /**
     * Postprocess DNN output
     * @param output DNN output blob
     * @param originalSize Original face size
     * @return Final enhanced face
     */
    cv::Mat postprocessDNN(const cv::Mat& output, const cv::Size& originalSize);

    /**
     * Check if file is a supported image format
     * @param filename File name to check
     * @return true if supported format (jpg, jpeg, png, bmp, tiff)
     */
    bool isSupportedImageFormat(const std::string& filename);

    /**
     * Generate output filename with enhancement suffix
     * @param inputPath Original file path
     * @param outputFolder Output directory
     * @param method Enhancement method used
     * @return Full output file path
     */
    std::string generateOutputPath(const std::string& inputPath, 
                                   const std::string& outputFolder,
                                   EnhancementMethod method);
};