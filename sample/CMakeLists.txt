# The sample of Qt: a window with what this Qt promises its users. Built as a user of the package builds it, alone on a
# clean machine (csqt6_project.py).
#
# Layout standalone: its workspace, _csw, is filled by csorchestrator.
cmake_minimum_required(VERSION 3.31)
include(csCMakeSetup)
# the minimum of Qt 6.12
cs_macos_deployment_target(14.4)
project(qtSample VERSION 1.0.0 LANGUAGES CXX)

include(csCMake)

cs_initialize_project(
  NAMESPACE qtSample
  CXX_STANDARD 17
  DEFAULT_CONFIG Release
  DEFAULT_COMPILE_PROFILES cscmake_checks_standard
)

cs_add_executable(qtSample)
cs_find_package(
  qtSample
  PRIVATE
  Qt6
  COMPONENTS Widgets OpenGL OpenGLWidgets Svg Sql Network
  REQUIRED
  CONFIG
)
cs_target_sources(
  qtSample
  PRIVATE main.cpp Checks.hpp Checks.cpp Window.hpp Window.cpp
)
set_target_properties(qtSample PROPERTIES AUTOMOC ON) # Window.hpp has a Q_OBJECT: moc runs on the clean machine
cs_target_link_libraries(
  qtSample
  PRIVATE Qt6::Widgets Qt6::OpenGL Qt6::OpenGLWidgets Qt6::Svg Qt6::Sql Qt6::Network
)

cs_deployment(sample TARGETS qtSample)
cs_deployment_qt_gui(sample)
# loaded at run time, nothing links them: the image formats, the driver of SQLite
if(LINUX)
  set(plugins plugins)
else()
  set(plugins bin)
endif()
cs_deployment(sample PLUGINS Qt6::QJpegPlugin Qt6::QTiffPlugin DESTINATION ${plugins}/imageformats)
cs_deployment(sample PLUGINS Qt6::QSQLiteDriverPlugin DESTINATION ${plugins}/sqldrivers)
