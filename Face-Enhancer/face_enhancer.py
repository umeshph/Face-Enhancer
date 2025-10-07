#!/usr/bin/env python3
"""
Face Enhancement Program - Python Version
==========================================

A high-performance face enhancement program that automatically detects and enhances
faces in images using OpenCV. Supports both classical image processing techniques
and deep learning-based enhancement.

Author: Face Enhancement Project
Version: 1.0.0
"""

import cv2
import numpy as np
import os
import sys
import argparse
import time
from pathlib import Path
from typing import List, Tuple, Optional


class FaceEnhancer:
    """Face enhancement class with multiple enhancement methods."""
    
    def __init__(self, cascade_path: str = "", model_path: str = ""):
        """
        Initialize the Face Enhancer.
        
        Args:
            cascade_path: Path to Haar cascade XML file
            model_path: Path to DNN model (optional)
        """
        self.cascade_loaded = False
        self.dnn_loaded = False
        
        # Enhancement parameters
        self.sharpen_strength = 1.5
        self.unsharp_amount = 1.2
        self.noise_reduction = 0.3
        
        # Load face detector
        self._load_face_detector(cascade_path)
        
        # Load DNN model if provided
        if model_path:
            self._load_dnn_model(model_path)
    
    def _load_face_detector(self, cascade_path: str):
        """Load Haar cascade face detector."""
        if cascade_path and os.path.exists(cascade_path):
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
        else:
            # Try default OpenCV cascade
            cascade_file = cv2.data.haarcascades + 'haarcascade_frontalface_alt.xml'
            self.face_cascade = cv2.CascadeClassifier(cascade_file)
        
        if not self.face_cascade.empty():
            self.cascade_loaded = True
            print(f"✓ Face cascade loaded successfully")
        else:
            print("⚠ Warning: Could not load face cascade")
    
    def _load_dnn_model(self, model_path: str):
        """Load DNN model for enhancement."""
        try:
            if os.path.exists(model_path):
                self.enhancement_net = cv2.dnn.readNet(model_path)
                self.dnn_loaded = True
                print(f"✓ DNN model loaded: {model_path}")
            else:
                print(f"⚠ Warning: DNN model not found: {model_path}")
        except Exception as e:
            print(f"⚠ Warning: Could not load DNN model: {e}")
    
    def detect_faces(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Improved face detection with multiple approaches.
        
        Args:
            image: Input image (BGR format)
            
        Returns:
            List of face rectangles (x, y, w, h)
        """
        if not self.cascade_loaded:
            return []
        
        # Convert to grayscale for detection
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Try multiple detection approaches for better results
        all_faces = []
        
        # Approach 1: Standard detection
        faces1 = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.05,  # More sensitive
            minNeighbors=3,
            minSize=(20, 20),  # Smaller minimum size
            maxSize=(500, 500)  # Larger maximum size
        )
        all_faces.extend(faces1)
        
        # Approach 2: Enhanced contrast detection
        enhanced_gray = cv2.equalizeHist(gray)
        faces2 = self.face_cascade.detectMultiScale(
            enhanced_gray,
            scaleFactor=1.1,
            minNeighbors=4,
            minSize=(25, 25),
            maxSize=(400, 400)
        )
        all_faces.extend(faces2)
        
        # Remove duplicate detections
        if len(all_faces) > 0:
            # Convert to list and remove duplicates based on overlap
            unique_faces = []
            for face in all_faces:
                is_duplicate = False
                for existing_face in unique_faces:
                    # Check for significant overlap
                    overlap = self._calculate_overlap(face, existing_face)
                    if overlap > 0.5:  # 50% overlap threshold
                        is_duplicate = True
                        break
                if not is_duplicate:
                    unique_faces.append(face)
            return unique_faces
        
        return all_faces
    
    def _calculate_overlap(self, face1, face2):
        """Calculate overlap ratio between two face rectangles."""
        x1, y1, w1, h1 = face1
        x2, y2, w2, h2 = face2
        
        # Calculate intersection
        xi1 = max(x1, x2)
        yi1 = max(y1, y2)
        xi2 = min(x1 + w1, x2 + w2)
        yi2 = min(y1 + h1, y2 + h2)
        
        if xi2 <= xi1 or yi2 <= yi1:
            return 0
        
        intersection = (xi2 - xi1) * (yi2 - yi1)
        union = w1 * h1 + w2 * h2 - intersection
        
        return intersection / union if union > 0 else 0
    
    def enhance_classical(self, face_roi: np.ndarray) -> np.ndarray:
        """
        Apply professional-grade face enhancement with clean, natural results.
        
        Args:
            face_roi: Face region of interest
            
        Returns:
            Enhanced face region with clean, natural appearance
        """
        if face_roi is None or face_roi.size == 0:
            return face_roi
            
        enhanced = face_roi.copy().astype(np.float32)
        
        # Step 1: Professional contrast enhancement
        enhanced = self._enhance_contrast_professional(enhanced)
        
        # Step 2: Intelligent detail enhancement
        enhanced = self._enhance_details_clean(enhanced)
        
        # Step 3: Subtle color correction
        enhanced = self._correct_colors_natural(enhanced)
        
        # Step 4: Final quality optimization
        enhanced = self._optimize_final_quality(enhanced)
        
        # Ensure proper data type and range
        enhanced = np.clip(enhanced, 0, 255).astype(np.uint8)
        
        return enhanced
    
    def _reduce_noise(self, image: np.ndarray, strength: float) -> np.ndarray:
        """Apply noise reduction."""
        if strength <= 0.0:
            return image
        
        h_param = int(strength * 10)
        return cv2.fastNlMeansDenoisingColored(image, None, h_param, h_param, 7, 21)
    

    
    def process_image(self, image: np.ndarray, method: str = "classical") -> np.ndarray:
        """
        Process a single image to enhance faces.
        
        Args:
            image: Input image
            method: Enhancement method ('classical', 'dnn', 'combined')
            
        Returns:
            Enhanced image
        """
        if image is None or image.size == 0:
            print("Error: Empty image provided")
            return image
        
        result = image.copy()
        
        # Detect faces
        faces = self.detect_faces(image)
        
        if len(faces) == 0:
            print("No faces detected in the image")
            return result
        
        print(f"Detected {len(faces)} face(s)")
        
        # Process each face
        for i, (x, y, w, h) in enumerate(faces):
            print(f"Processing face {i+1}/{len(faces)}...")
            
            # Extract face ROI
            face_roi = result[y:y+h, x:x+w]
            
            if face_roi.size == 0:
                continue
            
            # Apply enhancement
            if method == "classical":
                enhanced_face = self.enhance_classical(face_roi)
            elif method == "dnn" and self.dnn_loaded:
                enhanced_face = self.enhance_dnn(face_roi)
            elif method == "dnn" and not self.dnn_loaded:
                print("DNN not available, using classical method")
                enhanced_face = self.enhance_classical(face_roi)
            elif method == "combined":
                enhanced_face = self.enhance_classical(face_roi)
                if self.dnn_loaded:
                    enhanced_face = self.enhance_dnn(enhanced_face)
            else:
                enhanced_face = self.enhance_classical(face_roi)
            
            # Copy enhanced face back to result
            result[y:y+h, x:x+w] = enhanced_face
        
        return result
    
    def enhance_dnn(self, face_roi: np.ndarray) -> np.ndarray:
        """
        Apply DNN-based enhancement (placeholder implementation).
        
        Args:
            face_roi: Face region of interest
            
        Returns:
            Enhanced face region
        """
        # For now, fallback to classical enhancement
        # In a full implementation, this would use the loaded DNN model
        print("DNN enhancement not fully implemented, using classical method")
        return self.enhance_classical(face_roi)
    
    def process_batch(self, input_folder: str, output_folder: str, method: str = "classical") -> int:
        """
        Process all images in a folder.
        
        Args:
            input_folder: Path to input folder
            output_folder: Path to output folder
            method: Enhancement method
            
        Returns:
            Number of successfully processed images
        """
        input_path = Path(input_folder)
        output_path = Path(output_folder)
        
        if not input_path.exists():
            print(f"Error: Input folder does not exist: {input_folder}")
            return 0
        
        # Create output directory
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Supported image extensions
        supported_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif'}
        
        processed_count = 0
        image_files = []
        
        # Find all image files
        for ext in supported_extensions:
            image_files.extend(input_path.glob(f'*{ext}'))
            image_files.extend(input_path.glob(f'*{ext.upper()}'))
        
        if not image_files:
            print(f"No supported image files found in {input_folder}")
            return 0
        
        print(f"Found {len(image_files)} image(s) to process")
        print("-" * 50)
        
        # Process each image
        for i, image_file in enumerate(image_files, 1):
            print(f"\n[{i}/{len(image_files)}] Processing: {image_file.name}")
            
            try:
                # Load image
                image = cv2.imread(str(image_file))
                if image is None:
                    print(f"Error: Could not load {image_file.name}")
                    continue
                
                # Process image
                start_time = time.time()
                enhanced = self.process_image(image, method)
                process_time = time.time() - start_time
                
                # Generate output filename
                output_filename = f"{image_file.stem}_enhanced_{method}{image_file.suffix}"
                output_file = output_path / output_filename
                
                # Save enhanced image
                if cv2.imwrite(str(output_file), enhanced):
                    print(f"✓ Saved: {output_filename} ({process_time:.2f}s)")
                    processed_count += 1
                else:
                    print(f"✗ Failed to save: {output_filename}")
                    
            except Exception as e:
                print(f"✗ Error processing {image_file.name}: {e}")
        
        return processed_count
    
    def _enhance_contrast_professional(self, image: np.ndarray) -> np.ndarray:
        """Professional contrast enhancement using advanced techniques."""
        # Convert to LAB color space for better processing
        lab = cv2.cvtColor(image.astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
        l_channel, a_channel, b_channel = cv2.split(lab)
        
        # Apply adaptive histogram equalization with very conservative settings
        clahe = cv2.createCLAHE(clipLimit=1.2, tileGridSize=(8, 8))
        l_enhanced = clahe.apply(l_channel.astype(np.uint8)).astype(np.float32)
        
        # Smooth blend between original and enhanced
        alpha = 0.3  # Very conservative blending
        l_final = l_channel * (1 - alpha) + l_enhanced * alpha
        
        # Merge and convert back
        lab_final = cv2.merge([l_final, a_channel, b_channel])
        enhanced = cv2.cvtColor(lab_final.astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
        
        return enhanced
    
    def _enhance_details_clean(self, image: np.ndarray) -> np.ndarray:
        """Enhance details without creating artifacts or pixelation."""
        # Create a very gentle unsharp mask
        # Use small sigma for fine details
        blurred = cv2.GaussianBlur(image, (0, 0), 0.8)
        
        # Calculate difference (detail layer)
        detail_layer = image - blurred
        
        # Apply very conservative enhancement to details only
        enhancement_factor = 0.15  # Very subtle
        enhanced = image + (detail_layer * enhancement_factor)
        
        return enhanced
    
    def _correct_colors_natural(self, image: np.ndarray) -> np.ndarray:
        """Apply natural color correction without oversaturation."""
        # Convert to HSV for better color control
        hsv = cv2.cvtColor(image.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
        
        # Very subtle saturation boost (only 3%)
        hsv[:, :, 1] = hsv[:, :, 1] * 1.03
        hsv[:, :, 1] = np.clip(hsv[:, :, 1], 0, 255)
        
        # Minimal brightness adjustment (only 1%)
        hsv[:, :, 2] = hsv[:, :, 2] * 1.01
        hsv[:, :, 2] = np.clip(hsv[:, :, 2], 0, 255)
        
        # Convert back to BGR
        enhanced = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
        
        return enhanced
    
    def _optimize_final_quality(self, image: np.ndarray) -> np.ndarray:
        """Final quality optimization to ensure clean output."""
        # Apply gentle bilateral filter to smooth any artifacts while preserving edges
        # This removes any potential pixelation or harsh edges
        smoothed = cv2.bilateralFilter(
            image.astype(np.uint8), 
            d=5,           # Small neighborhood
            sigmaColor=10,  # Conservative color smoothing
            sigmaSpace=10   # Conservative spatial smoothing
        ).astype(np.float32)
        
        # Blend original with smoothed version
        alpha = 0.2  # Light smoothing
        final = image * (1 - alpha) + smoothed * alpha
        
        return final

    def set_enhancement_parameters(self, sharpen: float = 1.5, unsharp: float = 1.2, noise: float = 0.3):
        """Set enhancement parameters."""
        self.sharpen_strength = max(0.5, min(3.0, sharpen))
        self.unsharp_amount = max(0.5, min(2.0, unsharp))
        self.noise_reduction = max(0.0, min(1.0, noise))


def main():
    """Main function."""
    parser = argparse.ArgumentParser(
        description="Face Enhancement Program - Automatically enhance faces in images",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s image.jpg                                    # Enhance single image
  %(prog)s --method dnn image.jpg output/               # Use DNN enhancement
  %(prog)s --batch images/ output/                      # Process entire folder
  %(prog)s --sharpen 2.0 --unsharp 1.5 image.jpg       # Custom parameters
  %(prog)s --verbose --method combined images/ output/  # Full processing info
        """
    )
    
    parser.add_argument('input', help='Input image file or folder')
    parser.add_argument('output', nargs='?', default='../output/', 
                       help='Output folder (default: ../output/)')
    
    parser.add_argument('-m', '--method', choices=['classical', 'dnn', 'combined'],
                       default='classical', help='Enhancement method (default: classical)')
    parser.add_argument('-c', '--cascade', help='Path to Haar cascade XML file')
    parser.add_argument('-d', '--dnn-model', help='Path to DNN model file')
    parser.add_argument('-s', '--sharpen', type=float, default=1.5,
                       help='Sharpening strength 0.5-3.0 (default: 1.5)')
    parser.add_argument('-u', '--unsharp', type=float, default=1.2,
                       help='Unsharp mask amount 0.5-2.0 (default: 1.2)')
    parser.add_argument('-n', '--noise', type=float, default=0.3,
                       help='Noise reduction 0.0-1.0 (default: 0.3)')
    parser.add_argument('--batch', action='store_true',
                       help='Process entire folder (auto-detected if input is folder)')
    parser.add_argument('-v', '--verbose', action='store_true',
                       help='Enable verbose output')
    
    args = parser.parse_args()
    
    # Print header
    print("=" * 60)
    print("Face Enhancement Program v1.0 (Python Edition)")
    print(f"OpenCV Version: {cv2.__version__}")
    print("=" * 60)
    
    if args.verbose:
        print(f"\nConfiguration:")
        print(f"  Input: {args.input}")
        print(f"  Output: {args.output}")
        print(f"  Method: {args.method}")
        print(f"  Parameters: sharpen={args.sharpen}, unsharp={args.unsharp}, noise={args.noise}")
        if args.cascade:
            print(f"  Custom cascade: {args.cascade}")
        if args.dnn_model:
            print(f"  DNN model: {args.dnn_model}")
        print()
    
    try:
        # Initialize enhancer
        print("Initializing face enhancer...")
        enhancer = FaceEnhancer(args.cascade or "", args.dnn_model or "")
        
        if not enhancer.cascade_loaded:
            print("Error: Face detector not initialized properly")
            return 1
        
        # Set enhancement parameters
        enhancer.set_enhancement_parameters(args.sharpen, args.unsharp, args.noise)
        
        # Determine if input is a file or directory
        input_path = Path(args.input)
        is_directory = input_path.is_dir()
        
        if is_directory or args.batch:
            # Batch processing
            print(f"Processing images in folder: {args.input}")
            processed = enhancer.process_batch(args.input, args.output, args.method)
            
            print("\n" + "=" * 60)
            print("BATCH PROCESSING COMPLETE")
            print("=" * 60)
            print(f"Successfully processed: {processed} image(s)")
            print(f"Results saved to: {args.output}")
            
        else:
            # Single image processing
            print(f"Processing single image: {args.input}")
            
            # Load image
            image = cv2.imread(args.input)
            if image is None:
                print(f"Error: Could not load image: {args.input}")
                return 1
            
            # Process image
            start_time = time.time()
            enhanced = enhancer.process_image(image, args.method)
            process_time = time.time() - start_time
            
            # Create output directory
            output_path = Path(args.output)
            output_path.mkdir(parents=True, exist_ok=True)
            
            # Generate output filename
            input_file = Path(args.input)
            output_filename = f"{input_file.stem}_enhanced_{args.method}{input_file.suffix}"
            output_file = output_path / output_filename
            
            # Save result
            if cv2.imwrite(str(output_file), enhanced):
                print(f"\n✓ Enhanced image saved: {output_file}")
                print(f"  Processing time: {process_time:.2f} seconds")
                
                # Show comparison if verbose
                if args.verbose:
                    print("\nDisplaying before/after comparison...")
                    print("Press any key to close the comparison window")
                    
                    # Create side-by-side comparison
                    comparison = cv2.hconcat([image, enhanced])
                    
                    # Resize if too large
                    if comparison.shape[1] > 1200:
                        scale = 1200.0 / comparison.shape[1]
                        new_width = int(comparison.shape[1] * scale)
                        new_height = int(comparison.shape[0] * scale)
                        comparison = cv2.resize(comparison, (new_width, new_height))
                    
                    cv2.imshow('Before (Left) vs After (Right)', comparison)
                    cv2.waitKey(0)
                    cv2.destroyAllWindows()
            else:
                print(f"Error: Failed to save enhanced image")
                return 1
        
        print("\n🎉 Face enhancement completed successfully!")
        
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user")
        return 1
    except Exception as e:
        print(f"\nError: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())