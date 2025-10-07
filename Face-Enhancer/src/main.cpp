#include "FaceEnhancer.h"
#include <opencv2/opencv.hpp>
#include <iostream>
#include <string>
#include <filesystem>

namespace fs = std::filesystem;


void printUsage(const char* programName) {
    std::cout << "\nFace Enhancement Program" << std::endl;
    std::cout << "========================" << std::endl;
    std::cout << "\nUsage:" << std::endl;
    std::cout << "  " << programName << " [OPTIONS] INPUT [OUTPUT]" << std::endl;
    std::cout << "\nArguments:" << std::endl;
    std::cout << "  INPUT         Path to image file or folder containing images" << std::endl;
    std::cout << "  OUTPUT        Output folder (default: ./output/)" << std::endl;
    std::cout << "\nOptions:" << std::endl;
    std::cout << "  -h, --help              Show this help message" << std::endl;
    std::cout << "  -m, --method METHOD     Enhancement method:" << std::endl;
    std::cout << "                          classical (default) - Unsharp mask + sharpening" << std::endl;
    std::cout << "                          dnn - Deep learning enhancement" << std::endl;
    std::cout << "                          combined - Both methods" << std::endl;
    std::cout << "  -c, --cascade PATH      Path to Haar cascade XML file" << std::endl;
    std::cout << "  -d, --dnn-model PATH    Path to DNN model (ONNX format)" << std::endl;
    std::cout << "  -s, --sharpen VALUE     Sharpening strength (0.5-3.0, default: 1.5)" << std::endl;
    std::cout << "  -u, --unsharp VALUE     Unsharp mask amount (0.5-2.0, default: 1.2)" << std::endl;
    std::cout << "  -n, --noise VALUE       Noise reduction (0.0-1.0, default: 0.3)" << std::endl;
    std::cout << "  -v, --verbose           Enable verbose output" << std::endl;
    std::cout << "\nExamples:" << std::endl;
    std::cout << "  # Process single image with classical enhancement" << std::endl;
    std::cout << "  " << programName << " image.jpg" << std::endl;
    std::cout << "\n  # Process all images in a folder with DNN enhancement" << std::endl;
    std::cout << "  " << programName << " --method dnn ./images/ ./enhanced/" << std::endl;
    std::cout << "\n  # Use custom cascade and model" << std::endl;
    std::cout << "  " << programName << " -c cascade.xml -d model.onnx image.jpg" << std::endl;
    std::cout << "\n  # Adjust enhancement parameters" << std::endl;
    std::cout << "  " << programName << " --sharpen 2.0 --unsharp 1.5 --noise 0.5 image.jpg" << std::endl;
}


struct ProgramArgs {
    std::string inputPath;
    std::string outputPath = "./output/";
    std::string cascadePath;
    std::string modelPath;
    FaceEnhancer::EnhancementMethod method = FaceEnhancer::CLASSICAL;
    double sharpenStrength = 1.5;
    double unsharpAmount = 1.2;
    double noiseReduction = 0.3;
    bool verbose = false;
    bool showHelp = false;
};


bool parseArguments(int argc, char* argv[], ProgramArgs& args) {
    for (int i = 1; i < argc; ++i) {
        std::string arg = argv[i];
        
        if (arg == "-h" || arg == "--help") {
            args.showHelp = true;
            return true;
        }
        else if (arg == "-v" || arg == "--verbose") {
            args.verbose = true;
        }
        else if ((arg == "-m" || arg == "--method") && i + 1 < argc) {
            std::string method = argv[++i];
            if (method == "classical") {
                args.method = FaceEnhancer::CLASSICAL;
            } else if (method == "dnn") {
                args.method = FaceEnhancer::DNN_BASED;
            } else if (method == "combined") {
                args.method = FaceEnhancer::COMBINED;
            } else {
                std::cerr << "Error: Unknown method '" << method << "'" << std::endl;
                return false;
            }
        }
        else if ((arg == "-c" || arg == "--cascade") && i + 1 < argc) {
            args.cascadePath = argv[++i];
        }
        else if ((arg == "-d" || arg == "--dnn-model") && i + 1 < argc) {
            args.modelPath = argv[++i];
        }
        else if ((arg == "-s" || arg == "--sharpen") && i + 1 < argc) {
            args.sharpenStrength = std::stod(argv[++i]);
        }
        else if ((arg == "-u" || arg == "--unsharp") && i + 1 < argc) {
            args.unsharpAmount = std::stod(argv[++i]);
        }
        else if ((arg == "-n" || arg == "--noise") && i + 1 < argc) {
            args.noiseReduction = std::stod(argv[++i]);
        }
        else if (arg[0] == '-') {
            std::cerr << "Error: Unknown option '" << arg << "'" << std::endl;
            return false;
        }
        else if (args.inputPath.empty()) {
            args.inputPath = arg;
        }
        else if (args.outputPath == "./output/") {
            args.outputPath = arg;
        }
        else {
            std::cerr << "Error: Too many arguments" << std::endl;
            return false;
        }
    }
    
    return true;
}


bool validateArguments(const ProgramArgs& args) {
    if (args.inputPath.empty()) {
        std::cerr << "Error: No input path specified" << std::endl;
        return false;
    }
    
    if (!fs::exists(args.inputPath)) {
        std::cerr << "Error: Input path does not exist: " << args.inputPath << std::endl;
        return false;
    }
    
    if (!args.cascadePath.empty() && !fs::exists(args.cascadePath)) {
        std::cerr << "Error: Cascade file does not exist: " << args.cascadePath << std::endl;
        return false;
    }
    
    if (!args.modelPath.empty() && !fs::exists(args.modelPath)) {
        std::cerr << "Error: DNN model file does not exist: " << args.modelPath << std::endl;
        return false;
    }
    
    return true;
}


void printProcessingInfo(const ProgramArgs& args) {
    std::cout << "\nFace Enhancement Configuration:" << std::endl;
    std::cout << "==============================" << std::endl;
    std::cout << "Input: " << args.inputPath << std::endl;
    std::cout << "Output: " << args.outputPath << std::endl;
    
    std::cout << "Method: ";
    switch (args.method) {
        case FaceEnhancer::CLASSICAL:
            std::cout << "Classical (Unsharp + Sharpening)";
            break;
        case FaceEnhancer::DNN_BASED:
            std::cout << "Deep Learning";
            break;
        case FaceEnhancer::COMBINED:
            std::cout << "Combined (Classical + DNN)";
            break;
    }
    std::cout << std::endl;
    
    std::cout << "Parameters:" << std::endl;
    std::cout << "  Sharpen strength: " << args.sharpenStrength << std::endl;
    std::cout << "  Unsharp amount: " << args.unsharpAmount << std::endl;
    std::cout << "  Noise reduction: " << args.noiseReduction << std::endl;
    
    if (!args.cascadePath.empty()) {
        std::cout << "Custom cascade: " << args.cascadePath << std::endl;
    }
    if (!args.modelPath.empty()) {
        std::cout << "DNN model: " << args.modelPath << std::endl;
    }
    
    std::cout << std::endl;
}


int main(int argc, char* argv[]) {
    std::cout << "Face Enhancement Program v1.0" << std::endl;
    std::cout << "Built with OpenCV " << CV_VERSION << std::endl;
    
    ProgramArgs args;
    
    // Parse command line arguments
    if (!parseArguments(argc, argv, args)) {
        printUsage(argv[0]);
        return -1;
    }
    
    if (args.showHelp) {
        printUsage(argv[0]);
        return 0;
    }
    
    // Validate arguments
    if (!validateArguments(args)) {
        std::cout << "\nUse --help for usage information." << std::endl;
        return -1;
    }
    
    // Print processing information
    if (args.verbose) {
        printProcessingInfo(args);
    }
    
    try {
        // Initialize face enhancer
        std::cout << "Initializing face enhancer..." << std::endl;
        FaceEnhancer enhancer(args.cascadePath, args.modelPath);
        
        if (!enhancer.isInitialized()) {
            std::cerr << "Error: Failed to initialize face detector" << std::endl;
            std::cerr << "Make sure OpenCV is properly installed with cascade files" << std::endl;
            return -1;
        }
        
        // Set enhancement parameters
        enhancer.setEnhancementParameters(args.sharpenStrength, args.unsharpAmount, args.noiseReduction);
        
        // Check if input is a file or directory
        bool isDirectory = fs::is_directory(args.inputPath);
        
        if (isDirectory) {
            std::cout << "Processing images in folder: " << args.inputPath << std::endl;
            
            // Process batch
            int processedCount = enhancer.processBatch(args.inputPath, args.outputPath, args.method);
            
            std::cout << "\nBatch processing completed!" << std::endl;
            std::cout << "Successfully processed " << processedCount << " image(s)" << std::endl;
            std::cout << "Results saved to: " << args.outputPath << std::endl;
        }
        else {
            std::cout << "Processing single image: " << args.inputPath << std::endl;
            
            // Load image
            cv::Mat image = cv::imread(args.inputPath);
            if (image.empty()) {
                std::cerr << "Error: Could not load image: " << args.inputPath << std::endl;
                return -1;
            }
            
            // Process image
            cv::Mat enhanced = enhancer.processImage(image, args.method);
            
            // Create output directory if needed
            fs::create_directories(args.outputPath);
            
            // Generate output filename
            fs::path inputFile(args.inputPath);
            std::string outputFile = (fs::path(args.outputPath) / 
                ("enhanced_" + inputFile.filename().string())).string();
            
            // Save result
            if (cv::imwrite(outputFile, enhanced)) {
                std::cout << "Enhanced image saved to: " << outputFile << std::endl;
                
                // Show side-by-side comparison if verbose
                if (args.verbose) {
                    cv::Mat comparison;
                    cv::hconcat(image, enhanced, comparison);
                    
                    // Resize for display if too large
                    if (comparison.cols > 1200) {
                        double scale = 1200.0 / comparison.cols;
                        cv::resize(comparison, comparison, cv::Size(), scale, scale);
                    }
                    
                    cv::imshow("Before (Left) vs After (Right)", comparison);
                    std::cout << "Press any key to close the comparison window..." << std::endl;
                    cv::waitKey(0);
                    cv::destroyAllWindows();
                }
            } else {
                std::cerr << "Error: Failed to save enhanced image" << std::endl;
                return -1;
            }
        }
        
        std::cout << "\nFace enhancement completed successfully!" << std::endl;
        
    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << std::endl;
        return -1;
    } catch (...) {
        std::cerr << "Unknown error occurred" << std::endl;
        return -1;
    }
    
    return 0;
}
