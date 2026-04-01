cmake_minimum_required(VERSION 3.15...3.27)
cmake_policy(SET CMP0048 NEW)

if(DEFINED SKBUILD_PROJECT_NAME)
  set(_project_name ${SKBUILD_PROJECT_NAME})
else()
  set(_project_name booster_robotics_sdk)
endif()

if(DEFINED SKBUILD_PROJECT_VERSION)
  set(_project_version ${SKBUILD_PROJECT_VERSION})
else()
  set(_project_version 0.0.1)
endif()

project(
  ${_project_name}
  VERSION ${_project_version}
  LANGUAGES CXX)

option(BUILD_PYTHON_BINDING "Build Python Binding" off)
option(BUILD_EXAMPLES "Build C++ example executables" on)


set(CMAKE_POSITION_INDEPENDENT_CODE ON)
set(CMAKE_CXX_STANDARD 17)

set(BOOSTER_SDK_INCLUDE_DIR ${PROJECT_SOURCE_DIR}/include)
set(BOOSTER_SDK_THIRD_PARTY_INCLUDE_DIR ${PROJECT_SOURCE_DIR}/third_party/include)
set(BOOSTER_SDK_COMPAT_ROOT ${PROJECT_SOURCE_DIR}/.deps/runtime/prefix/usr)

set(BOOSTER_SDK_CPU_ARCH ${CMAKE_SYSTEM_PROCESSOR})
if(BOOSTER_SDK_CPU_ARCH STREQUAL "amd64")
    set(BOOSTER_SDK_CPU_ARCH x86_64)
endif()

set(BOOSTER_SDK_LIB_DIR ${PROJECT_SOURCE_DIR}/lib/${BOOSTER_SDK_CPU_ARCH})
set(BOOSTER_SDK_THIRD_PARTY_LIB_DIR ${PROJECT_SOURCE_DIR}/third_party/lib/${BOOSTER_SDK_CPU_ARCH})
set(BOOSTER_SDK_SYSTEM_INCLUDE_DIR)
set(BOOSTER_SDK_SYSTEM_LIB_DIRS)
set(BOOSTER_SDK_RUNTIME_LIBS)
set(BOOSTER_SDK_LINK_LIBRARIES booster_robotics_sdk.a)
set(BOOSTER_SDK_BUILD_RPATH)
set(BOOSTER_SDK_STUBGEN_LD_LIBRARY_PATH)

if(EXISTS "${BOOSTER_SDK_COMPAT_ROOT}/lib/libfastrtps.so")
    set(BOOSTER_SDK_SYSTEM_INCLUDE_DIR ${BOOSTER_SDK_COMPAT_ROOT}/include)
    set(BOOSTER_SDK_SYSTEM_LIB_DIRS
        ${BOOSTER_SDK_COMPAT_ROOT}/lib
        ${BOOSTER_SDK_COMPAT_ROOT}/lib/${BOOSTER_SDK_CPU_ARCH}-linux-gnu)
    list(APPEND BOOSTER_SDK_LINK_LIBRARIES
        fastrtps
        fastcdr
        foonathan_memory)
    set(BOOSTER_SDK_RUNTIME_LIBS
        ${BOOSTER_SDK_COMPAT_ROOT}/lib/libfastrtps.so.2.13
        ${BOOSTER_SDK_COMPAT_ROOT}/lib/libfastrtps.so.2.13.6
        ${BOOSTER_SDK_COMPAT_ROOT}/lib/libfastcdr.so.2
        ${BOOSTER_SDK_COMPAT_ROOT}/lib/libfastcdr.so.2.2.6
        ${BOOSTER_SDK_COMPAT_ROOT}/lib/${BOOSTER_SDK_CPU_ARCH}-linux-gnu/libfoonathan_memory.so.0.7.3)
    list(JOIN BOOSTER_SDK_SYSTEM_LIB_DIRS ";" BOOSTER_SDK_BUILD_RPATH)
    list(JOIN BOOSTER_SDK_SYSTEM_LIB_DIRS ":" BOOSTER_SDK_STUBGEN_LD_LIBRARY_PATH)
endif()

if(EXISTS "${PROJECT_SOURCE_DIR}/third_party/lib/${BOOSTER_SDK_CPU_ARCH}/20")
    set(BOOSTER_SDK_THIRD_PARTY_LIB_DIR ${PROJECT_SOURCE_DIR}/third_party/lib/${BOOSTER_SDK_CPU_ARCH}/20)
elseif(EXISTS "${PROJECT_SOURCE_DIR}/third_party/lib/${BOOSTER_SDK_CPU_ARCH}/22")
    set(BOOSTER_SDK_THIRD_PARTY_LIB_DIR ${PROJECT_SOURCE_DIR}/third_party/lib/${BOOSTER_SDK_CPU_ARCH}/22)
endif()

if(NOT BOOSTER_SDK_SYSTEM_INCLUDE_DIR)
    list(APPEND BOOSTER_SDK_LINK_LIBRARIES
        fastrtps
        fastcdr
        libfoonathan_memory-0.7.3.a)
    set(BOOSTER_SDK_RUNTIME_LIBS
        ${BOOSTER_SDK_THIRD_PARTY_LIB_DIR}/libfastrtps.so
        ${BOOSTER_SDK_THIRD_PARTY_LIB_DIR}/libfastcdr.so)
endif()

include_directories(
    BEFORE
    ${BOOSTER_SDK_INCLUDE_DIR}
    ${BOOSTER_SDK_SYSTEM_INCLUDE_DIR}
    ${BOOSTER_SDK_THIRD_PARTY_INCLUDE_DIR})
link_directories(
    ${BOOSTER_SDK_LIB_DIR}
    ${BOOSTER_SDK_SYSTEM_LIB_DIRS}
    ${BOOSTER_SDK_THIRD_PARTY_LIB_DIR})

if(BUILD_EXAMPLES)
    add_executable(b1_loco_example_client example/high_level/b1_loco_example_client.cpp)
    add_executable(b1_arm_sdk_example_client example/high_level/b1_arm_sdk_example.cpp)
    add_executable(b1_7dof_arm_sdk_example_client example/high_level/b1_7dof_arm_sdk_example.cpp)
    add_executable(b1_low_level_publisher example/low_level/low_level_publisher.cpp)
    add_executable(b1_low_level_subscriber example/low_level/low_level_subscriber.cpp)
    add_executable(low_level_hand_data_subscriber example/low_level/low_level_hand_data_subscriber.cpp)
    add_executable(b1_low_sdk_example example/low_level/b1_low_sdk_example.cpp)
    add_executable(b1_7dof_arm_low_sdk_example example/low_level/b1_7dof_arm_low_sdk_example.cpp)
    add_executable(odometer_example example/low_level/odometer_example.cpp)
    add_executable(battery_state_subscriber example/low_level/battery_state_subscriber.cpp)

    foreach(example_target
            b1_loco_example_client
            b1_arm_sdk_example_client
            b1_7dof_arm_sdk_example_client
            b1_low_level_publisher
            b1_low_level_subscriber
            low_level_hand_data_subscriber
            b1_low_sdk_example
            b1_7dof_arm_low_sdk_example
            odometer_example
            battery_state_subscriber)
        target_link_libraries(${example_target} PRIVATE ${BOOSTER_SDK_LINK_LIBRARIES})
    endforeach()
endif()

if(BUILD_PYTHON_BINDING)
    find_package(Python3 REQUIRED COMPONENTS Interpreter Development.Module)
    message(STATUS "Python3 executable: ${Python3_EXECUTABLE}")

    execute_process(
        COMMAND ${Python3_EXECUTABLE} -c "import sysconfig; print(sysconfig.get_paths()['purelib'])"
        OUTPUT_VARIABLE PYTHON_SITE_PACKAGES
        OUTPUT_STRIP_TRAILING_WHITESPACE
    )

    include_directories(${Python3_INCLUDE_DIRS})
    find_package(pybind11 CONFIG REQUIRED)

    python3_add_library(booster_robotics_sdk_python MODULE python/binding.cpp WITH_SOABI)
    target_link_options(booster_robotics_sdk_python PRIVATE "-Wl,--no-as-needed")
    target_link_libraries(booster_robotics_sdk_python PRIVATE pybind11::headers ${BOOSTER_SDK_LINK_LIBRARIES})

    target_compile_definitions(booster_robotics_sdk_python PRIVATE VERSION_INFO=${PROJECT_VERSION})
    set_target_properties(
        booster_robotics_sdk_python
        PROPERTIES
            BUILD_RPATH "${BOOSTER_SDK_BUILD_RPATH};${BOOSTER_SDK_THIRD_PARTY_LIB_DIR}"
            INSTALL_RPATH "$ORIGIN")

    find_program(PYBIND11_STUBGEN_EXECUTABLE pybind11-stubgen)
    if(NOT PYBIND11_STUBGEN_EXECUTABLE)
        message(FATAL_ERROR "pybind11-stubgen not found")
    endif()

    add_custom_command(
        TARGET booster_robotics_sdk_python
        POST_BUILD
        COMMAND ${CMAKE_COMMAND} -E env
            "PYTHONPATH=${CMAKE_CURRENT_BINARY_DIR}"
            "LD_LIBRARY_PATH=${BOOSTER_SDK_STUBGEN_LD_LIBRARY_PATH}:${BOOSTER_SDK_THIRD_PARTY_LIB_DIR}"
            pybind11-stubgen -o ${CMAKE_CURRENT_BINARY_DIR} booster_robotics_sdk_python
    )

    install(TARGETS booster_robotics_sdk_python LIBRARY DESTINATION ${SKBUILD_PLATLIB_DIR})
    install(FILES ${BOOSTER_SDK_RUNTIME_LIBS} DESTINATION ${SKBUILD_PLATLIB_DIR})
    install(FILES ${CMAKE_CURRENT_BINARY_DIR}/booster_robotics_sdk_python.pyi DESTINATION ${SKBUILD_PLATLIB_DIR} OPTIONAL)    
endif()
