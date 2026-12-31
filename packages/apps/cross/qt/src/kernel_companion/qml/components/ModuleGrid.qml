import QtQuick
import QtQuick.Layouts

Flow {
    id: grid
    property var modules: []
    spacing: 4

    Repeater {
        model: grid.modules
        delegate: Rectangle {
            required property var modelData
            width: 24
            height: 24
            radius: 6
            color: !modelData.active ? theme.surfaceAlt
                : modelData.quality > 0.75 ? theme.successSoft
                : modelData.quality > 0.4 ? theme.warningSoft
                : theme.surfaceAlt
            border.width: 1
            border.color: !modelData.active ? theme.line
                : modelData.quality > 0.75 ? theme.successBorder
                : modelData.quality > 0.4 ? theme.warningBorder
                : theme.warning

            Text {
                anchors.centerIn: parent
                text: modelData.module
                color: modelData.active ? theme.text : theme.textMuted
                font.pixelSize: 8
                font.weight: Font.Medium
            }
        }
    }
}
