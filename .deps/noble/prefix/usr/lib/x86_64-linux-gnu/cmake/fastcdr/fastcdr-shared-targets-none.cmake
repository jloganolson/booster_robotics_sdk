#----------------------------------------------------------------
# Generated CMake target import file for configuration "None".
#----------------------------------------------------------------

# Commands may need to know the format version.
set(CMAKE_IMPORT_FILE_VERSION 1)

# Import target "fastcdr" for configuration "None"
set_property(TARGET fastcdr APPEND PROPERTY IMPORTED_CONFIGURATIONS NONE)
set_target_properties(fastcdr PROPERTIES
  IMPORTED_LOCATION_NONE "/usr/lib/x86_64-linux-gnu/libfastcdr.so.1.1.0"
  IMPORTED_SONAME_NONE "libfastcdr.so.1"
  )

list(APPEND _cmake_import_check_targets fastcdr )
list(APPEND _cmake_import_check_files_for_fastcdr "/usr/lib/x86_64-linux-gnu/libfastcdr.so.1.1.0" )

# Commands beyond this point should not need to know the version.
set(CMAKE_IMPORT_FILE_VERSION)
