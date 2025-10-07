#!/usr/bin/env python3
"""
Video Demo Creator
==================

Creates a video demonstration showing before/after face enhancement results.
"""

import cv2
import numpy as np
import os
from pathlib import Path
import argparse


def create_comparison_image(original_path, enhanced_path, title="Face Enhancement Comparison"):
    """Create a side-by-side comparison image with better layout."""
    # Load images
    original = cv2.imread(original_path)
    enhanced = cv2.imread(enhanced_path)
    
    if original is None or enhanced is None:
        return None
    
    # Set target dimensions for better quality
    target_height = 480  # Higher resolution
    target_width = 640
    
    # Resize both images to same size
    original_resized = cv2.resize(original, (target_width, target_height))
    enhanced_resized = cv2.resize(enhanced, (target_width, target_height))
    
    # Create comparison image with padding
    padding = 20
    text_area_height = 80
    total_width = (target_width * 2) + (padding * 3)
    total_height = target_height + text_area_height + padding
    
    # Create background
    comparison_with_text = np.zeros((total_height, total_width, 3), dtype=np.uint8)
    comparison_with_text.fill(50)  # Dark gray background
    
    # Place images with padding
    y_start = text_area_height
    comparison_with_text[y_start:y_start+target_height, padding:padding+target_width] = original_resized
    comparison_with_text[y_start:y_start+target_height, (padding*2)+target_width:(padding*2)+(target_width*2)] = enhanced_resized
    
    # Add title (centered at top)
    title_font_scale = 0.8
    title_thickness = 2
    title_size = cv2.getTextSize(title, cv2.FONT_HERSHEY_SIMPLEX, title_font_scale, title_thickness)[0]
    title_x = (total_width - title_size[0]) // 2
    cv2.putText(comparison_with_text, title, (title_x, 35), 
               cv2.FONT_HERSHEY_SIMPLEX, title_font_scale, (255, 255, 255), title_thickness)
    
    # Add labels (centered under each image)
    label_font_scale = 0.6
    label_thickness = 2
    
    # BEFORE label
    before_text = "ORIGINAL"
    before_size = cv2.getTextSize(before_text, cv2.FONT_HERSHEY_SIMPLEX, label_font_scale, label_thickness)[0]
    before_x = padding + (target_width - before_size[0]) // 2
    cv2.putText(comparison_with_text, before_text, (before_x, 60), 
               cv2.FONT_HERSHEY_SIMPLEX, label_font_scale, (100, 100, 255), label_thickness)
    
    # AFTER label
    after_text = "ENHANCED"
    after_size = cv2.getTextSize(after_text, cv2.FONT_HERSHEY_SIMPLEX, label_font_scale, label_thickness)[0]
    after_x = (padding * 2) + target_width + (target_width - after_size[0]) // 2
    cv2.putText(comparison_with_text, after_text, (after_x, 60), 
               cv2.FONT_HERSHEY_SIMPLEX, label_font_scale, (100, 255, 100), label_thickness)
    
    return comparison_with_text


def create_video_demo(images_dir, output_dir, video_output="face_enhancement_demo.mp4"):
    """Create a video demo showing face enhancement results."""
    
    images_path = Path(images_dir)
    output_path = Path(output_dir)
    
    if not images_path.exists() or not output_path.exists():
        print("Error: Input directories don't exist")
        return False
    
    # Find matching pairs of original and enhanced images
    original_files = []
    enhanced_files = []
    
    for orig_file in images_path.glob("*.JPG"):
        enhanced_name = f"{orig_file.stem}_enhanced_classical{orig_file.suffix}"
        enhanced_file = output_path / enhanced_name
        
        if enhanced_file.exists():
            original_files.append(str(orig_file))
            enhanced_files.append(str(enhanced_file))
    
    if not original_files:
        print("No matching image pairs found")
        return False
    
    print(f"Found {len(original_files)} image pairs for video demo")
    
    # Video settings
    fps = 1  # 1 frame per second (1 second per image)
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    
    # Create first comparison to get dimensions
    first_comparison = create_comparison_image(original_files[0], enhanced_files[0])
    if first_comparison is None:
        print("Error creating comparison image")
        return False
    
    height, width = first_comparison.shape[:2]
    
    # Initialize video writer
    video_writer = cv2.VideoWriter(video_output, fourcc, fps, (width, height))
    
    if not video_writer.isOpened():
        print("Error: Could not open video writer")
        return False
    
    print(f"Creating video: {video_output}")
    print(f"Video dimensions: {width}x{height}")
    print(f"Frame rate: {fps} fps")
    
    # Create video frames
    for i, (orig_path, enh_path) in enumerate(zip(original_files, enhanced_files)):
        print(f"Processing frame {i+1}/{len(original_files)}: {Path(orig_path).name}")
        
        # Create comparison image with better title
        filename = Path(orig_path).stem
        comparison = create_comparison_image(
            orig_path, 
            enh_path, 
            f"Face Enhancement: {filename} ({i+1}/{len(original_files)})"
        )
        
        if comparison is not None:
            # Resize to match video dimensions if needed
            if comparison.shape[:2] != (height, width):
                comparison = cv2.resize(comparison, (width, height))
            
            # Write frame multiple times to control display duration
            for _ in range(fps * 4):  # 4 seconds per image for better viewing
                video_writer.write(comparison)
    
    # Create final summary frame
    summary_frame = np.zeros((height, width, 3), dtype=np.uint8)
    summary_frame.fill(30)  # Dark background
    
    # Calculate text positions
    center_x = width // 2
    center_y = height // 2
    
    # Title
    title = "Face Enhancement Demo Complete!"
    title_size = cv2.getTextSize(title, cv2.FONT_HERSHEY_SIMPLEX, 1.2, 3)[0]
    title_x = (width - title_size[0]) // 2
    cv2.putText(summary_frame, title, (title_x, center_y - 80), 
               cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
    
    # Stats
    stats = f"Enhanced {len(original_files)} images with face detection"
    stats_size = cv2.getTextSize(stats, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)[0]
    stats_x = (width - stats_size[0]) // 2
    cv2.putText(summary_frame, stats, (stats_x, center_y - 20), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (100, 255, 100), 2)
    
    # Technology
    tech = "Built with OpenCV 4.12.0 and Python"
    tech_size = cv2.getTextSize(tech, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]
    tech_x = (width - tech_size[0]) // 2
    cv2.putText(summary_frame, tech, (tech_x, center_y + 40), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (128, 128, 255), 2)
    
    # Write summary frame
    for _ in range(fps * 4):  # 4 seconds
        video_writer.write(summary_frame)
    
    video_writer.release()
    
    print(f"✅ Video demo created successfully: {video_output}")
    print(f"📊 Video stats:")
    print(f"  - Duration: ~{len(original_files) * 3 + 3} seconds")
    print(f"  - Frames: {(len(original_files) + 1) * fps * 3}")
    print(f"  - Resolution: {width}x{height}")
    
    return True


def main():
    """Main function."""
    parser = argparse.ArgumentParser(description="Create video demo of face enhancement results")
    parser.add_argument("--images", default="images", help="Directory with original images")
    parser.add_argument("--enhanced", default="output", help="Directory with enhanced images")  
    parser.add_argument("--output", default="face_enhancement_demo.mp4", help="Output video file")
    
    args = parser.parse_args()
    
    print("🎬 Face Enhancement Video Demo Creator")
    print("="*50)
    
    success = create_video_demo(args.images, args.enhanced, args.output)
    
    if success:
        print("\n🎉 Video demo creation completed!")
        print(f"📹 Video saved as: {args.output}")
        print("\nYou can now:")
        print(f"1. Watch the demo video: {args.output}")
        print("2. Share it to demonstrate the face enhancement capabilities")
        print("3. Use it for presentations or documentation")
    else:
        print("\n❌ Video demo creation failed!")
        return 1
    
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())