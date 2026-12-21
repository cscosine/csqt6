#include "Window.hpp"

#include "Checks.hpp"

#include <QHBoxLayout>
#include <QLabel>
#include <QVBoxLayout>

#include <iostream>

void View::initializeGL() {
  initializeOpenGLFunctions();
  const QSurfaceFormat said = context()->format();
  m_version = std::to_string(said.majorVersion()) + "." + std::to_string(said.minorVersion());
}

void View::paintGL() {
  glClearColor(0.1F, 0.3F, 0.6F, 1.0F);
  glClear(GL_COLOR_BUFFER_BIT);
  emit painted();
}

Window::Window() : m_view(new View(this)) {
  auto *centre = new QWidget(this);
  auto *columns = new QHBoxLayout(centre);
  auto *lines = new QVBoxLayout();
  columns->addLayout(lines);
  columns->addWidget(m_view, 1);
  for (const checks::Check &check : checks::all()) {
    const QString line = check.name + (check.passed ? ": passed" : ": FAILED");
    lines->addWidget(new QLabel(line, centre));
    std::cout << line.toStdString() << std::endl;
    m_passed = m_passed && check.passed;
  }
  setCentralWidget(centre);
  resize(640, 480);
}
