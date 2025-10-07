cmake_minimum_required(VERSION 3.12)
project(FaceEnhancer VERSION 1.0.0)

# Set C++ standard
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Add compile options
if(MSVC)
    add_compile_options(/W4)
else()
    add_compile_options(-Wall -Wextra -pedantic)
endif()

# Find required packages
find_package(OpenCV REQUIRED)
if(NOT OpenCV_FOUND)
    message(FATAL_ERROR "OpenCV not found. Please install OpenCV and set OpenCV_DIR")
endif()

# Print OpenCV information
message(STATUS "OpenCV library status:")
message(STATUS "    version: ${OpenCV_VERSION}")
message(STATUS "    libraries: ${OpenCV_LIBS}")
message(STATUS "    include path: ${OpenCV_INCLUDE_DIRS}")

# Check for required OpenCV modules
set(REQUIRED_OPENCV_MODULES opencv_core opencv_imgproc opencv_imgcodecs opencv_objdetect opencv_dnn opencv_photo opencv_highgui)
foreach(module ${REQUIRED_OPENCV_MODULES})
    find_library(${module}_LIB ${module} HINTS ${OpenCV_LIBRARY_DIRS})
    if(NOT ${module}_LIB)
        message(WARNING "OpenCV module ${module} not found - some features may not work")
    else()
        message(STATUS "Found OpenCV module: ${module}")
    endif()
endforeach()

# Include directories
include_directories(${OpenCV_INCLUDE_DIRS})
include_directories(src)

# Source files
set(SOURCES
    src/main.cpp
    src/FaceEnhancer.cpp
)

# Headers
set(HEADERS
    src/FaceEnhancer.h
)

# Create executable
add_executable(${PROJECT_NAME} ${SOURCES} ${HEADERS})

# Link libraries
target_link_libraries(${PROJECT_NAME} ${OpenCV_LIBS})

# Set output directory
set_target_properties(${PROJECT_NAME} PROPERTIES
    RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin
)

# Copy cascade files if they exist in OpenCV installation
if(EXISTS "${OpenCV_DIR}/../../../share/opencv4/haarcascades")
    file(COPY "${OpenCV_DIR}/../../../share/opencv4/haarcascades/"
         DESTINATION "${CMAKE_BINARY_DIR}/cascades/")
    message(STATUS "Copied Haar cascades to build directory")
elseif(EXISTS "${OpenCV_DIR}/../../etc/haarcascades")
    file(COPY "${OpenCV_DIR}/../../etc/haarcascades/"
         DESTINATION "${CMAKE_BINARY_DIR}/cascades/")
    message(STATUS "Copied Haar cascades to build directory")
else()
    message(WARNING "Haar cascade files not found in OpenCV installation")
endif()

# Create directories in build folder
file(MAKE_DIRECTORY "${CMAKE_BINARY_DIR}/images")
file(MAKE_DIRECTORY "${CMAKE_BINARY_DIR}/output")
file(MAKE_DIRECTORY "${CMAKE_BINARY_DIR}/models")

# Installation (optional)
install(TARGETS ${PROJECT_NAME} 
        RUNTIME DESTINATION bin)

# CPack configuration for packaging
set(CPACK_PACKAGE_NAME "FaceEnhancer")
set(CPACK_PACKAGE_VERSION "1.0.0")
set(CPACK_PACKAGE_DESCRIPTION_SUMMARY "Automatic face enhancement program using OpenCV")
set(CPACK_PACKAGE_VENDOR "Face Enhancement Project")
set(CPACK_RESOURCE_FILE_LICENSE "${CMAKE_SOURCE_DIR}/LICENSE")
set(CPACK_RESOURCE_FILE_README "${CMAKE_SOURCE_DIR}/README.md")

include(CPack)

# Print build information
message(STATUS "")
message(STATUS "=== Face Enhancement Program Build Configuration ===")
message(STATUS "Build type: ${CMAKE_BUILD_TYPE}")
message(STATUS "C++ Compiler: ${CMAKE_CXX_COMPILER_ID} ${CMAKE_CXX_COMPILER_VERSION}")
message(STATUS "C++ Standard: ${CMAKE_CXX_STANDARD}")
message(STATUS "OpenCV Version: ${OpenCV_VERSION}")
message(STATUS "Install prefix: ${CMAKE_INSTALL_PREFIX}")
message(STATUS "")
message(STATUS "Build commands:")
message(STATUS "  mkdir build && cd build")
if(WIN32)
    message(STATUS "  cmake ..")
    message(STATUS "  cmake --build . --config Release")
else()
    message(STATUS "  cmake -DCMAKE_BUILD_TYPE=Release ..")
    message(STATUS "  make -j$(nproc)")
endif()
message(STATUS "")