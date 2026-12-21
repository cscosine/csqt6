#include "Checks.hpp"

#include <QBuffer>
#include <QByteArray>
#include <QHostAddress>
#include <QImage>
#include <QPainter>
#include <QSqlDatabase>
#include <QSqlQuery>
#include <QSvgRenderer>
#include <QTcpServer>
#include <QTcpSocket>

#include <memory>

namespace {

constexpr int kSize = 32;
constexpr int kTimeout = 5000;

// An image written in the format and read back, by a plugin of Qt.
bool imageFormat(const char *format) {
  QImage image(kSize, kSize, QImage::Format_RGB32);
  image.fill(Qt::white);
  QByteArray bytes;
  QBuffer buffer(&bytes);
  if (!buffer.open(QIODevice::WriteOnly) || !image.save(&buffer, format)) {
    return false;
  }
  const QImage read = QImage::fromData(bytes, format);
  return read.size() == image.size() && qGray(read.pixel(1, 1)) > 250;
}

bool svg() {
  QSvgRenderer renderer(QByteArray(R"(<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1">
<rect width="1" height="1" fill="#ff0000"/></svg>)"));
  QImage image(kSize, kSize, QImage::Format_RGB32);
  image.fill(Qt::white);
  QPainter painter(&image);
  renderer.render(&painter);
  painter.end();
  return renderer.isValid() && image.pixelColor(kSize / 2, kSize / 2) == QColor(Qt::red);
}

bool sqlite() {
  QSqlDatabase database = QSqlDatabase::addDatabase("QSQLITE");
  database.setDatabaseName(":memory:");
  if (!database.open()) {
    return false;
  }
  QSqlQuery query(database);
  return query.exec("CREATE TABLE camera (name TEXT)") && query.exec("INSERT INTO camera VALUES ('left')") &&
         query.exec("SELECT name FROM camera") && query.next() && query.value(0).toString() == "left";
}

// A text from a socket to another one, on this machine.
bool network() {
  QTcpServer server;
  if (!server.listen(QHostAddress::LocalHost)) {
    return false;
  }
  QTcpSocket client;
  client.connectToHost(server.serverAddress(), server.serverPort());
  if (!client.waitForConnected(kTimeout) || !server.waitForNewConnection(kTimeout)) {
    return false;
  }
  const std::unique_ptr<QTcpSocket> served(server.nextPendingConnection());
  client.write("hello");
  return client.waitForBytesWritten(kTimeout) && served->waitForReadyRead(kTimeout) && served->readAll() == "hello";
}

} // namespace

std::vector<checks::Check> checks::all() {
  return {
      {"JPEG", imageFormat("jpeg")}, {"TIFF", imageFormat("tiff")}, {"SVG", svg()},
      {"SQLite", sqlite()},          {"Network", network()},
  };
}
