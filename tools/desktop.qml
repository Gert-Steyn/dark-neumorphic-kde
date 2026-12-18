// A whole-desktop mock-up: wallpaper, desktop widget, decorated window, floating panel, open popup.
// Rendered by tools/preview.sh desktop (sandboxed: points KDE at ./dist).
import QtQuick
import QtQuick.Layouts
import QtQuick.Window
import org.kde.plasma.components as PC3
import org.kde.ksvg as KSvg
import org.kde.kirigami as Kirigami

Window {
    width: 1600; height: 900; visible: true
    readonly property string dist: Qt.application.arguments[Qt.application.arguments.length - 2]
    readonly property string deco: dist + "/aurorae/themes/NeuDark"
    readonly property var pad: [PADT, PADR, PADB, PADL]

    component Card: Item {
        default property alias content: body.data
        property string path: "dialogs/background"
        KSvg.FrameSvgItem {
            x: -margins.left; y: -margins.top
            width: parent.width + margins.left + margins.right; height: parent.height + margins.top + margins.bottom
            imagePath: parent.path; prefix: "shadow"
        }
        KSvg.FrameSvgItem { id: body; anchors.fill: parent; imagePath: parent.path }
    }

    Image {
        id: root
        anchors.fill: parent
        source: "file://" + dist + "/wallpapers/NeuDark/contents/images/3840x2160.png"
        fillMode: Image.PreserveAspectCrop

        // desktop widget
        Card {
            x: 48; y: 48; width: 260; height: 190; path: "widgets/background"
            Column { anchors.centerIn: parent; spacing: 0
                PC3.Label { text: "14:42"; font.pixelSize: 64; font.weight: Font.Bold; anchors.horizontalCenter: parent.horizontalCenter }
                PC3.Label { text: "FRIDAY · 18 DECEMBER"; font.pixelSize: 11; font.letterSpacing: 1.2; opacity: 0.6; anchors.horizontalCenter: parent.horizontalCenter } }
        }

        // window with the Aurorae decoration
        Item {
            x: 330 - pad[3]; y: 70 - pad[0]
            width: 860 + pad[1] + pad[3]; height: 560 + pad[0] + pad[2]
            KSvg.FrameSvgItem { anchors.fill: parent; imagePath: deco + "/decoration.svg"; prefix: "decoration" }
            PC3.Label { x: pad[3]; y: pad[0] + 5; width: 860; height: 22; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; text: "Home — Dolphin" }
            Row { x: pad[3] + 860 - 10 - width; y: pad[0] + 5; spacing: 6
                Repeater { model: ["minimize", "maximize", "close"]
                    KSvg.FrameSvgItem { width: 22; height: 22; imagePath: deco + "/" + modelData + ".svg"; prefix: "active" } } }
            Row { x: pad[3] + 10; y: pad[0] + 5; spacing: 6
                KSvg.FrameSvgItem { width: 22; height: 22; imagePath: deco + "/alldesktops.svg"; prefix: "active" } }
            // client
            Rectangle {
                x: pad[3] + 2; y: pad[0] + 32; width: 856; height: 526; color: "#292c31"
                RowLayout {
                    anchors.fill: parent; anchors.margins: 14; spacing: 14
                    ColumnLayout {
                        Layout.preferredWidth: 190; Layout.maximumWidth: 190; Layout.fillWidth: false; Layout.fillHeight: true; spacing: 2
                        PC3.Label { text: "PLACES"; font.pixelSize: 10; font.letterSpacing: 1.2; opacity: 0.6; Layout.leftMargin: 8; Layout.bottomMargin: 4 }
                        Repeater {
                            model: [["user-home", "Home", "selected"], ["user-desktop", "Desktop", ""], ["folder-documents", "Documents", "hover"], ["folder-download", "Downloads", ""], ["folder-music", "Music", ""], ["folder-pictures", "Pictures", ""], ["user-trash", "Trash", ""]]
                            KSvg.FrameSvgItem {
                                Layout.fillWidth: true; Layout.preferredHeight: 34
                                imagePath: "widgets/viewitem"; prefix: modelData[2] || "normal"
                                RowLayout { anchors.fill: parent; anchors.leftMargin: 14; spacing: 10
                                    Kirigami.Icon { source: modelData[0]; Layout.preferredWidth: 18; Layout.preferredHeight: 18 }
                                    PC3.Label { text: modelData[1]; Layout.fillWidth: true } }
                            }
                        }
                        Item { Layout.fillHeight: true }
                        PC3.Label { text: "412 GB free of 1 TB"; font.pixelSize: 11; opacity: 0.6; Layout.leftMargin: 8 }
                        PC3.ProgressBar { Layout.fillWidth: true; from: 0; to: 100; value: 59; Layout.leftMargin: 8; Layout.rightMargin: 8 }
                    }
                    KSvg.FrameSvgItem {
                        Layout.fillWidth: true; Layout.fillHeight: true
                        imagePath: "widgets/frame"; prefix: "sunken"
                        ColumnLayout {
                            anchors.fill: parent; anchors.margins: 16; spacing: 14
                            RowLayout {
                                PC3.ToolButton { icon.name: "go-previous" }
                                PC3.ToolButton { icon.name: "go-next" }
                                PC3.TextField { Layout.fillWidth: true; text: "/home/gerts" }
                                PC3.ToolButton { icon.name: "view-list-icons"; checkable: true; checked: true }
                                PC3.ToolButton { icon.name: "view-list-details" }
                            }
                            GridLayout {
                                columns: 6; columnSpacing: 22; rowSpacing: 14
                                Repeater {
                                    model: ["folder-documents", "folder-download", "folder-music", "folder-pictures", "folder-videos", "folder-development", "folder-templates", "folder-publicshare", "text-x-python", "image-png", "application-pdf", "text-plain"]
                                    Column { spacing: 6
                                        Kirigami.Icon { source: modelData; width: 64; height: 64 }
                                        PC3.Label { text: ["Documents","Downloads","Music","Pictures","Videos","Projects","Templates","Public","build.py","shot.png","notes.pdf","todo.txt"][index]; width: 64; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight; font.pixelSize: 12 } }
                                }
                            }
                            Item { Layout.fillHeight: true }
                            RowLayout { Layout.fillWidth: true
                                PC3.Label { text: "12 items"; opacity: 0.6; Layout.fillWidth: true }
                                PC3.Slider { from: 0; to: 100; value: 45; Layout.preferredWidth: 160 } }
                        }
                    }
                }
            }
        }

        // open popup (volume) above the tray
        Card {
            x: 1170; y: 420; width: 380; height: 370
            ColumnLayout {
                anchors.fill: parent; anchors.margins: 18; spacing: 12
                RowLayout { PC3.Label { text: "Audio Volume"; font.pixelSize: 17; font.weight: Font.Medium; Layout.fillWidth: true }
                    PC3.ToolButton { icon.name: "configure" } }
                KSvg.FrameSvgItem { Layout.fillWidth: true; Layout.preferredHeight: 6; imagePath: "widgets/plasmoidheading"; prefix: "header"; Layout.leftMargin: -18; Layout.rightMargin: -18 }
                RowLayout { Kirigami.Icon { source: "audio-speakers"; Layout.preferredWidth: 22; Layout.preferredHeight: 22 }
                    PC3.Label { text: "Speakers"; Layout.fillWidth: true } PC3.Label { text: "64%"; opacity: 0.7 } }
                PC3.Slider { Layout.fillWidth: true; from: 0; to: 100; value: 64 }
                RowLayout { Kirigami.Icon { source: "audio-headphones"; Layout.preferredWidth: 22; Layout.preferredHeight: 22 }
                    PC3.Label { text: "Headphones"; Layout.fillWidth: true } PC3.Label { text: "30%"; opacity: 0.7 } }
                PC3.Slider { Layout.fillWidth: true; from: 0; to: 100; value: 30 }
                RowLayout { PC3.Label { text: "Raise maximum volume"; Layout.fillWidth: true } PC3.Switch { checked: true } }
                RowLayout { PC3.Label { text: "Play sound on change"; Layout.fillWidth: true } PC3.Switch { checked: false } }
                Item { Layout.fillHeight: true }
                RowLayout { Item { Layout.fillWidth: true } PC3.Button { text: "Mixer"; icon.name: "view-media-equalizer" } }
            }
        }

        // floating panel
        Card {
            path: "widgets/panel-background"
            x: 300; y: 820; width: 1000; height: 52
            RowLayout {
                anchors.fill: parent; anchors.margins: 4; spacing: 4
                KSvg.FrameSvgItem { Layout.preferredWidth: 44; Layout.fillHeight: true; imagePath: "widgets/tasks"; prefix: "normal"
                    Kirigami.Icon { anchors.centerIn: parent; width: 28; height: 28; source: "start-here-kde-plasma" } }
                Repeater {
                    model: [["normal", "applications-internet"], ["focus", "system-file-manager"], ["hover", "utilities-terminal"], ["normal", "accessories-text-editor"], ["attention", "mail-message"], ["normal", "preferences-system"]]
                    KSvg.FrameSvgItem { Layout.preferredWidth: 52; Layout.fillHeight: true; imagePath: "widgets/tasks"; prefix: modelData[0]
                        Kirigami.Icon { anchors.centerIn: parent; width: 28; height: 28; source: modelData[1] } }
                }
                Item { Layout.fillWidth: true }
                Repeater { model: ["network-wireless", "audio-volume-high", "battery-080"]
                    KSvg.FrameSvgItem { Layout.preferredWidth: 32; Layout.fillHeight: true; imagePath: "widgets/tasks"; prefix: index == 1 ? "focus" : "normal"
                        Kirigami.Icon { anchors.centerIn: parent; width: 20; height: 20; source: modelData } } }
                Column { Layout.rightMargin: 10; Layout.leftMargin: 8
                    PC3.Label { text: "14:42"; font.weight: Font.Medium; anchors.horizontalCenter: parent.horizontalCenter }
                    PC3.Label { text: "18/12/2026"; font.pixelSize: 10; opacity: 0.6; anchors.horizontalCenter: parent.horizontalCenter } }
            }
        }
    }

    Timer { interval: 2000; running: true
        onTriggered: root.grabToImage(r => { r.saveToFile(Qt.application.arguments[Qt.application.arguments.length - 1]); Qt.quit() }) }
}
