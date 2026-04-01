#----------------------------------------------------------------
# Generated CMake target import file for configuration "None".
#----------------------------------------------------------------

# Commands may need to know the format version.
set(CMAKE_IMPORT_FILE_VERSION 1)

# Import target "foonathan_memory" for configuration "None"
set_property(TARGET foonathan_memory APPEND PROPERTY IMPORTED_CONFIGURATIONS NONE)
set_target_properties(foonathan_memory PROPERTIES
  IMPORTED_LOCATION_NONE "${_IMPORT_PREFIX}/lib/x86_64-linux-gnu/libfoonathan_memory.so.0.7.3"
  IMPORTED_SONAME_NONE "libfoonathan_memory.so.0.7.3"
  )

list(APPEND _cmake_import_check_targets foonathan_memory )
list(APPEND _cmake_import_check_files_for_foonathan_memory "${_IMPORT_PREFIX}/lib/x86_64-linux-gnu/libfoonathan_memory.so.0.7.3" )

# Commands beyond this point should not need to know the version.
set(CMAKE_IMPORT_FILE_VERSION)
