// A window with what this Qt promises. With --smoke it ends by itself, once the view is painted: exit code 0 when
// everything passed.

#include "Window.hpp"

#include <QApplication>
#include <QSurfaceFormat>

#include <cstdlib>
#include <iostream>

int main(int argc, char *argv[]) {
  // asked for, before the application starts: macOS gives OpenGL 2.1 to who does not
  QSurfaceFormat format = QSurfaceFormat::defaultFormat();
  format.setVersion(3, 3);
  format.setProfile(QSurfaceFormat::CoreProfile);
  QSurfaceFormat::setDefaultFormat(format);

  QApplication app(argc, argv);
  Window window;
  if (QApplication::arguments().contains("--smoke")) {
    QObject::connect(&window.view(), &View::painted, &window, [&window] {
      std::cout << "platform " << QApplication::platformName().toStdString() << ", OpenGL " << window.view().version()
                << '\n'
                << (window.passed() ? "Qt: passed" : "Qt: FAILED") << std::endl;
      // no teardown: Mesa's software OpenGL can hang there on Windows, and nothing is left to check
      std::_Exit(window.passed() ? 0 : 1);
    });
  }
  window.show();
  return QApplication::exec();
}
