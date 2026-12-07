cmake_minimum_required(VERSION 3.31)
include("${CMAKE_CURRENT_LIST_DIR}/cmake/single-app/Defaults.cmake")
project(Thinking_Space)

option(THINKING_SPACE_ICON_PREVIEW_ONLY "Build only the native macOS icon review host" OFF)

if(THINKING_SPACE_ICON_PREVIEW_ONLY)
    if(NOT APPLE OR CMAKE_SYSTEM_NAME STREQUAL "iOS")
        message(FATAL_ERROR "The icon review host requires macOS")
    endif()
    find_package(iiSDKCore 0.16 CONFIG REQUIRED COMPONENTS Runtime)
    find_package(iiGUI CONFIG REQUIRED)
    add_executable(Thinking_Space MACOSX_BUNDLE App/IconPreview.cpp)
    target_compile_features(Thinking_Space PRIVATE cxx_std_23)
    target_link_libraries(Thinking_Space PRIVATE iiGUI::iiGUI)
    # Use a distinct bundle and identifier so an icon review cannot replace a
    # previously built product application.
    set_target_properties(Thinking_Space PROPERTIES
        OUTPUT_NAME "Thinking_Space_IconPreview"
        RUNTIME_OUTPUT_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}/build"
        MACOSX_BUNDLE_GUI_IDENTIFIER "com.iisacc.thinkingspace.iconpreview")
else()
    set(CMAKE_CXX_STANDARD 20)
    set(CMAKE_AUTOMOC ON)
    set(CMAKE_AUTORCC ON)
    set(CMAKE_AUTOUIC ON)
    find_package(Qt6 COMPONENTS Core Gui Widgets REQUIRED)

    if(APPLE AND TARGET WrapOpenGL::WrapOpenGL)
        # Qt 6.8's OpenGL wrapper still advertises AGL, which current SDKs omit.
        # The arm64 Widgets application does not call the legacy AGL API.
        get_target_property(_opengl_links WrapOpenGL::WrapOpenGL INTERFACE_LINK_LIBRARIES)
        list(FILTER _opengl_links EXCLUDE REGEX "(^|[ /])AGL($|[ /.])|AGL\\.framework")
        set_property(TARGET WrapOpenGL::WrapOpenGL PROPERTY INTERFACE_LINK_LIBRARIES "${_opengl_links}")
    endif()

    add_executable(Thinking_Space src/main.cpp)
    set_target_properties(Thinking_Space PROPERTIES
        MACOSX_BUNDLE_GUI_IDENTIFIER "com.iisacc.thinkingspace")
    target_link_libraries(Thinking_Space PRIVATE Qt::Core Qt::Gui Qt::Widgets)

    # Apply after Qt/LVRS finalizers, which may enable bundles for test targets.
    include("${CMAKE_CURRENT_SOURCE_DIR}/cmake/single-app/SingleApp.cmake")
    product_plain_executables("${CMAKE_SOURCE_DIR}" Thinking_Space)
    cmake_language(DEFER CALL product_single_app Thinking_Space "")
endif()

set_target_properties(Thinking_Space PROPERTIES
    MACOSX_BUNDLE_BUNDLE_NAME "Thinking Space")

if(APPLE AND NOT CMAKE_SYSTEM_NAME STREQUAL "iOS")
    set(thinking_space_icon "${CMAKE_CURRENT_SOURCE_DIR}/resources/AppIcon.icns")
    if(NOT EXISTS "${thinking_space_icon}")
        message(FATAL_ERROR "The application icon is missing: ${thinking_space_icon}")
    endif()
    set_target_properties(Thinking_Space PROPERTIES MACOSX_BUNDLE_ICON_FILE "AppIcon.icns")
    set_property(TARGET Thinking_Space APPEND PROPERTY LINK_DEPENDS "${thinking_space_icon}")
    # Development bundles reference the single asset under resources/. A
    # distributable package must materialize the icon inside the bundle.
    add_custom_command(TARGET Thinking_Space POST_BUILD
        COMMAND "${CMAKE_COMMAND}" -E make_directory "$<TARGET_BUNDLE_CONTENT_DIR:Thinking_Space>/Resources"
        COMMAND "${CMAKE_COMMAND}" -E create_symlink
            "${thinking_space_icon}" "$<TARGET_BUNDLE_CONTENT_DIR:Thinking_Space>/Resources/AppIcon.icns"
        VERBATIM)
endif()

if(NOT THINKING_SPACE_ICON_PREVIEW_ONLY)
    product_deploy_app(Thinking_Space "")
endif()

include(CTest)
if(BUILD_TESTING)
    find_package(Python3 REQUIRED COMPONENTS Interpreter)
    add_test(NAME ThinkingSpace.DeployReport
        COMMAND "${Python3_EXECUTABLE}" -B -m unittest discover
                -s "${CMAKE_CURRENT_SOURCE_DIR}/tests" -p test_deploy_report.py)
    if(APPLE AND NOT CMAKE_SYSTEM_NAME STREQUAL "iOS")
        add_test(NAME ThinkingSpace.AppIcon
            COMMAND "${CMAKE_COMMAND}" -E env
                "THINKING_SPACE_ICON_BUNDLE=$<TARGET_BUNDLE_DIR:Thinking_Space>"
                "${Python3_EXECUTABLE}" -B -m unittest discover
                -s "${CMAKE_CURRENT_SOURCE_DIR}/tests" -p test_app_icon.py)
    endif()
endif()
