import QtQuick

// Neu Dark splash: the gradient orb glowing on charcoal, an inset progress track that fills.
Rectangle {
    id: root
    color: "#292c31"
    property int stage

    onStageChanged: {
        if (stage == 2) { intro.running = true }
        if (stage == 5) { introText.opacity = 0 }
    }

    Item {
        id: content
        anchors.fill: parent
        opacity: 0
        OpacityAnimator on opacity { id: intro; running: false; from: 0; to: 1; duration: 600; easing.type: Easing.InOutQuad }

        Image {
            id: orb
            anchors.centerIn: parent
            anchors.verticalCenterOffset: -40
            source: "images/orb.svg"
            sourceSize.width: 220; sourceSize.height: 220
            SequentialAnimation on scale {
                loops: Animation.Infinite
                NumberAnimation { from: 1.0; to: 1.05; duration: 1400; easing.type: Easing.InOutSine }
                NumberAnimation { from: 1.05; to: 1.0; duration: 1400; easing.type: Easing.InOutSine }
            }
        }

        Text {
            id: introText
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: orb.bottom
            anchors.topMargin: 8
            text: "PLASMA"
            color: "#9097a1"
            font.pixelSize: 13
            font.letterSpacing: 4
            font.family: "Montserrat"
            Behavior on opacity { NumberAnimation { duration: 400 } }
        }

        // inset track
        Rectangle {
            id: track
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: introText.bottom
            anchors.topMargin: 28
            width: 200; height: 6; radius: 3
            gradient: Gradient {
                GradientStop { position: 0.0; color: "#1b1d21" }
                GradientStop { position: 1.0; color: "#292c31" }
            }
            Rectangle {
                height: parent.height; radius: 3
                width: Math.max(height, parent.width * Math.min(1, root.stage / 6))
                Behavior on width { NumberAnimation { duration: 450; easing.type: Easing.OutCubic } }
                gradient: Gradient {
                    orientation: Gradient.Horizontal
                    GradientStop { position: 0.0; color: "#dc5cff" }
                    GradientStop { position: 0.5; color: "#8b52ff" }
                    GradientStop { position: 1.0; color: "#2a6bff" }
                }
            }
        }
    }
}
