import SwiftUI

/// The whole app: the game, edge to edge. When a TV connects, the monster moves there and the
/// phone becomes the food tray.
struct HomeView: View {
    private var tv: TVDisplay { .shared }

    private static let wall = Color(red: 0.165, green: 0.604, blue: 0.612)

    var body: some View {
        GameView(screen: .phone)
            .ignoresSafeArea()
            .background(Self.wall.ignoresSafeArea())
            .statusBarHidden()
            .persistentSystemOverlays(.hidden)
            // Small hands flick from the edges, so the first swipe there belongs to the game.
            .defersSystemGestures(on: .all)
            .onAppear {
                Haptics.shared.prepare()
                UIApplication.shared.isIdleTimerDisabled = true
                tv.show {
                    GameView(screen: .tv)
                        .ignoresSafeArea()
                        .background(Self.wall.ignoresSafeArea())
                }
            }
            .onChange(of: tv.isConnected) { _, connected in
                if !connected { GameLink.shared.tvDisconnected() }
            }
    }
}
