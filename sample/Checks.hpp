#pragma once

#include <QString>

#include <vector>

// What Qt does without a window.
namespace checks {

struct Check {
  QString name;
  bool passed;
};

std::vector<Check> all();

} // namespace checks
