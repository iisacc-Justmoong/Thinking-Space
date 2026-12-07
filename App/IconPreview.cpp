#include <iiGUI/Host.h>

#include <iostream>

// Owns one iiGUI application driver on the main thread for the duration of
// an explicitly requested Dock-icon review. No product window or view is
// created. The native host owns its event loop and quits through the normal
// application menu; errors are reported and produce a nonzero exit status.
int main() {
    ii::gui::Host host({.title = "Thinking Space"});
    if (const auto configured = host.set_application_driver(true); !configured) {
        std::cerr << "Unable to configure the icon review host: "
                  << configured.error().message << '\n';
        return 1;
    }
    if (const auto result = host.run(); !result) {
        std::cerr << "Unable to run the icon review host: "
                  << result.error().message << '\n';
        return 1;
    }
    return 0;
}
