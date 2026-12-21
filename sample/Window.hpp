#pragma once

#include <QMainWindow>
#include <QOpenGLFunctions>
#include <QOpenGLWidget>

#include <string>

// A view of OpenGL, one colour, which says the version of its context.
class View : public QOpenGLWidget, protected QOpenGLFunctions {
  Q_OBJECT

public:
  using QOpenGLWidget::QOpenGLWidget;

  [[nodiscard]] const std::string &version() const { return m_version; }

signals:
  void painted();

protected:
  void initializeGL() override;
  void paintGL() override;

private:
  std::string m_version;
};

// The checks in a table, beside the view.
class Window : public QMainWindow {
  Q_OBJECT

public:
  Window();

  [[nodiscard]] const View &view() const { return *m_view; }
  [[nodiscard]] bool passed() const { return m_passed; }

private:
  View *m_view; // Qt's: its parent deletes it
  bool m_passed = true;
};
