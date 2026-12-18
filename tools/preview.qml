// Offscreen preview of Plasma Components + raw theme frames, saved as a PNG.
// Run via tools/preview.sh (it points KDE at ./dist without touching your config).
import QtQuick
import QtQuick.Layouts
import QtQuick.Window
import org.kde.plasma.components as PC3
import org.kde.ksvg as KSvg
import org.kde.kirigami as Kirigami

Window {
    id: win
    width: 1100; height: 760; visible: true
    color: "#292c31"

    component Frame: KSvg.FrameSvgItem {
        Layout.preferredWidth: 150; Layout.preferredHeight: 40
    }
    component Caption: PC3.Label { font.pixelSize: 11; opacity: 0.7 }

    Rectangle {
        id: root
        anchors.fill: parent
        color: "#292c31"

        // A popup-like card with its shadow, like Kickoff or the system tray
        KSvg.FrameSvgItem {
            x: 30 - margins.left; y: 30 - margins.top
            width: 400 + margins.left + margins.right; height: 330 + margins.top + margins.bottom
            imagePath: "dialogs/background"; prefix: "shadow"
        }
        KSvg.FrameSvgItem {
            id: dlg
            x: 30; y: 30; width: 400; height: 330
            imagePath: "dialogs/background"
            ColumnLayout {
                anchors.fill: parent; anchors.margins: 18; spacing: 12
                PC3.Label { text: "Audio Volume"; font.pixelSize: 18; font.weight: Font.Medium }
                KSvg.FrameSvgItem { Layout.fillWidth: true; Layout.preferredHeight: 8; imagePath: "widgets/plasmoidheading"; prefix: "header"; Layout.leftMargin: -18; Layout.rightMargin: -18 }
                RowLayout { PC3.Label { text: "Speakers"; Layout.fillWidth: true } PC3.Switch { checked: true } }
                PC3.Slider { Layout.fillWidth: true; from: 0; to: 100; value: 64 }
                RowLayout { PC3.Label { text: "Microphone"; Layout.fillWidth: true } PC3.Switch { checked: false } }
                PC3.Slider { Layout.fillWidth: true; from: 0; to: 100; value: 22 }
                PC3.ProgressBar { Layout.fillWidth: true; from: 0; to: 100; value: 70 }
                RowLayout {
                    spacing: 14
                    PC3.Button { text: "Apply"; icon.name: "dialog-ok" }
                    PC3.Button { text: "Pressed"; down: true }
                    PC3.ToolButton { icon.name: "configure"; checkable: true; checked: true }
                    PC3.ToolButton { icon.name: "view-refresh" }
                }
            }
        }

        // Controls column
        ColumnLayout {
            x: 470; y: 30; width: 280; spacing: 12
            PC3.TextField { Layout.fillWidth: true; placeholderText: "Search…" }
            PC3.TextField { Layout.fillWidth: true; text: "focused"; focus: true; Component.onCompleted: forceActiveFocus() }
            RowLayout { PC3.CheckBox { text: "Check"; checked: true } PC3.CheckBox { text: "Off" } }
            RowLayout { PC3.RadioButton { text: "Radio"; checked: true } PC3.RadioButton { text: "Other" } }
            PC3.TabBar {
                Layout.fillWidth: true
                PC3.TabButton { text: "Apps" }
                PC3.TabButton { text: "Places" }
            }
            PC3.ItemDelegate { Layout.fillWidth: true; text: "Highlighted delegate"; highlighted: true }
            PC3.ComboBox { Layout.fillWidth: true; model: ["Combo box", "B"] }
            PC3.SpinBox { value: 42 }
        }

        // Raw frame states
        GridLayout {
            x: 790; y: 30; columns: 1; rowSpacing: 6
            Caption { text: "viewitem hover / selected" }
            Frame { imagePath: "widgets/viewitem"; prefix: "hover" }
            Frame { imagePath: "widgets/viewitem"; prefix: "selected" }
            Caption { text: "button toolbutton-hover / focus" }
            Frame { imagePath: "widgets/button"; prefix: "toolbutton-hover" }
            Item { Layout.preferredWidth: 150; Layout.preferredHeight: 40
                Frame { anchors.fill: parent; imagePath: "widgets/button"; prefix: "normal" }
                Frame { anchors.fill: parent; anchors.margins: -margins.left; imagePath: "widgets/button"; prefix: "focus" } }
            Caption { text: "lineedit hover" }
            Item { Layout.preferredWidth: 150; Layout.preferredHeight: 34
                Frame { anchors.fill: parent; imagePath: "widgets/lineedit"; prefix: "base" }
                Frame { anchors.fill: parent; anchors.margins: -margins.left; imagePath: "widgets/lineedit"; prefix: "hover" } }
            Caption { text: "frame sunken / raised" }
            Frame { imagePath: "widgets/frame"; prefix: "sunken" }
            Frame { imagePath: "widgets/frame"; prefix: "raised" }
        }

        // Panel strip with tasks
        Item {
            x: 30; y: 420; width: 1040; height: 56
            KSvg.FrameSvgItem {
                x: -margins.left; y: -margins.top; width: parent.width + margins.left + margins.right; height: parent.height + margins.top + margins.bottom
                imagePath: "widgets/panel-background"; prefix: "shadow"
            }
            KSvg.FrameSvgItem { anchors.fill: parent; imagePath: "widgets/panel-background" }
            Row {
                x: 12; y: 6; spacing: 6
                Repeater {
                    model: [["normal","firefox"],["hover","org.kde.dolphin"],["focus","utilities-terminal"],["attention","kmail"],["minimized","kate"],["progress","system-software-update"]]
                    KSvg.FrameSvgItem {
                        width: 100; height: 44
                        imagePath: "widgets/tasks"; prefix: modelData[0]
                        Kirigami.Icon { anchors.centerIn: parent; width: 24; height: 24; source: modelData[1] }
                    }
                }
            }
        }

        // Desktop widget + tooltip
        KSvg.FrameSvgItem {
            x: 30 - margins.left; y: 520 - margins.top
            width: 300 + margins.left + margins.right; height: 200 + margins.top + margins.bottom
            imagePath: "widgets/background"; prefix: "shadow"
        }
        KSvg.FrameSvgItem {
            x: 30; y: 520; width: 300; height: 200; imagePath: "widgets/background"
            Column { anchors.centerIn: parent; spacing: 2
                PC3.Label { text: "21°"; font.pixelSize: 64; font.bold: true; anchors.horizontalCenter: parent.horizontalCenter }
                PC3.Label { text: "PARTLY CLOUDY"; font.pixelSize: 11; font.letterSpacing: 1; opacity: 0.7; anchors.horizontalCenter: parent.horizontalCenter } }
        }
        KSvg.FrameSvgItem {
            x: 380 - margins.left; y: 540 - margins.top
            width: 220 + margins.left + margins.right; height: 60 + margins.top + margins.bottom
            imagePath: "widgets/tooltip"; prefix: "shadow"
        }
        KSvg.FrameSvgItem {
            x: 380; y: 540; width: 220; height: 60; imagePath: "widgets/tooltip"
            PC3.Label { anchors.centerIn: parent; text: "Tooltip text" }
        }
        PC3.ScrollBar { x: 640; y: 520; height: 200; orientation: Qt.Vertical; size: 0.3; position: 0.2; policy: PC3.ScrollBar.AlwaysOn }
        PC3.ScrollBar { x: 670; y: 700; width: 300; orientation: Qt.Horizontal; size: 0.4; position: 0.1; policy: PC3.ScrollBar.AlwaysOn }
    }

    Timer {
        interval: 1500; running: true
        onTriggered: root.grabToImage(r => { r.saveToFile(Qt.application.arguments[Qt.application.arguments.length - 1]); Qt.quit() })
    }
}
