// Minimal replacement for the part of gflags that SQLCheck's main.cpp uses.
//
// SQLCheck uses gflags only to read its command line. Real gflags needs CMake to
// generate its headers, so this header lets the unmodified SQLCheck sources compile
// with a single compiler command. It affects only argument parsing, not the analysis.
#pragma once

#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <map>
#include <string>

namespace gflags {

struct Flag {
  bool* boolean = nullptr;
  std::string* text = nullptr;
  std::uint64_t* number = nullptr;
};

inline std::map<std::string, Flag>& Registry() {
  static std::map<std::string, Flag> flags;
  return flags;
}

struct Register {
  Register(const char* name, bool* value) { Registry()[name].boolean = value; }
  Register(const char* name, std::string* value) { Registry()[name].text = value; }
  Register(const char* name, std::uint64_t* value) { Registry()[name].number = value; }
};

inline void SetUsageMessage(const char*) {}
inline void SetVersionString(const char*) {}
inline void ShutDownCommandLineFlags() {}

inline void ParseCommandLineFlags(int* argc, char*** argv, bool) {
  for (int index = 1; index < *argc; index++) {
    std::string name = (*argv)[index];
    name.erase(0, name.find_first_not_of('-'));
    std::string value;
    bool has_value = false;
    const std::size_t equals = name.find('=');
    if (equals != std::string::npos) {
      value = name.substr(equals + 1);
      name = name.substr(0, equals);
      has_value = true;
    }
    auto flag = Registry().find(name);
    if (flag == Registry().end()) {
      continue;
    }
    if (flag->second.boolean != nullptr) {
      *flag->second.boolean = !has_value || value != "false";
      continue;
    }
    if (!has_value && index + 1 < *argc) {
      value = (*argv)[++index];
    }
    if (flag->second.text != nullptr) {
      *flag->second.text = value;
    } else {
      *flag->second.number = std::strtoull(value.c_str(), nullptr, 10);
    }
  }
}

}  // namespace gflags

#define DEFINE_bool(name, value, help) \
  bool FLAGS_##name = value;           \
  static gflags::Register register_##name(#name, &FLAGS_##name)
#define DEFINE_string(name, value, help) \
  std::string FLAGS_##name = value;      \
  static gflags::Register register_##name(#name, &FLAGS_##name)
#define DEFINE_uint64(name, value, help) \
  std::uint64_t FLAGS_##name = value;    \
  static gflags::Register register_##name(#name, &FLAGS_##name)
