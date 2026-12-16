import AVFoundation
import SwiftUI
import WebKit

/// The game itself is `game.html`, drawn in a web view. With a TV connected there are two of
/// them, one per screen, and this passes messages between the two.
@MainActor
final class GameLink: NSObject, WKScriptMessageHandler, WKNavigationDelegate {
    static let shared = GameLink()

    enum Screen: String {
        /// On its own the phone plays the whole game. It becomes the food tray when a TV joins.
        case phone = "solo"
        /// Just the monster.
        case tv
    }

    private weak var phone: WKWebView?
    private weak var tv: WKWebView?

    func makeWebView(for screen: Screen) -> WKWebView {
        let config = WKWebViewConfiguration()
        config.mediaTypesRequiringUserActionForPlayback = []
        config.allowsInlineMediaPlayback = true
        config.preferences.isTextInteractionEnabled = false
        config.userContentController.add(self, name: "game")
        config.userContentController.addUserScript(WKUserScript(
            source: "window.GAME_ROLE = '\(screen.rawValue)'",
            injectionTime: .atDocumentStart, forMainFrameOnly: true))
        // His recorded lines. Only the phone needs them, since it plays the sound for both screens.
        if screen == .phone,
           let file = Bundle.main.url(forResource: "voice", withExtension: "json"),
           let voice = try? String(contentsOf: file, encoding: .utf8) {
            config.userContentController.addUserScript(WKUserScript(
                source: "window.VOICE = \(voice)",
                injectionTime: .atDocumentStart, forMainFrameOnly: true))
        }

        let view = WKWebView(frame: .zero, configuration: config)
        view.navigationDelegate = self
        view.isOpaque = false
        view.backgroundColor = .clear
        view.scrollView.backgroundColor = .clear
        view.scrollView.isScrollEnabled = false
        view.scrollView.contentInsetAdjustmentBehavior = .never
        view.allowsLinkPreview = false
        #if DEBUG
        view.isInspectable = true
        #endif

        switch screen {
        case .phone: phone = view
        case .tv: tv = view
        }
        load(view)
        return view
    }

    /// The TV is gone, so the phone goes back to being the whole game.
    func tvDisconnected() {
        tv = nil
        send(["t": "gone"], to: phone)
    }

    private func load(_ view: WKWebView) {
        guard let page = Bundle.main.url(forResource: "game", withExtension: "html") else { return }
        view.loadFileURL(page, allowingReadAccessTo: page.deletingLastPathComponent())
    }

    private func send(_ message: [String: Any], to view: WKWebView?) {
        guard let view,
              let data = try? JSONSerialization.data(withJSONObject: message),
              let json = String(data: data, encoding: .utf8) else { return }
        view.evaluateJavaScript("window.monsterFeeder && monsterFeeder.receive(\(json))", completionHandler: nil)
    }

    // MARK: Messages from the game

    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        guard let body = message.body as? [String: Any], let type = body["t"] as? String else { return }
        if type == "haptic" {
            // Whichever screen it came from, the phone is the one in your hand.
            play(body["k"] as? String)
            return
        }
        send(body, to: message.webView === tv ? phone : tv)
    }

    private func play(_ kind: String?) {
        switch kind {
        case "key": Haptics.shared.play(.key)
        case "press": Haptics.shared.play(.press)
        case "release": Haptics.shared.play(.release)
        default: Haptics.shared.play(.click)
        }
    }

    // MARK: Navigation

    /// iOS can shut a web view down to free memory. Start the game again if it does.
    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        load(webView)
    }
}

/// One screen of the game.
struct GameView: UIViewRepresentable {
    let screen: GameLink.Screen

    func makeUIView(context: Context) -> WKWebView {
        // Play with the phone on silent, like any game.
        try? AVAudioSession.sharedInstance().setCategory(.playback)
        return GameLink.shared.makeWebView(for: screen)
    }

    func updateUIView(_ view: WKWebView, context: Context) {}

    static func dismantleUIView(_ view: WKWebView, coordinator: ()) {
        view.configuration.userContentController.removeScriptMessageHandler(forName: "game")
    }
}
