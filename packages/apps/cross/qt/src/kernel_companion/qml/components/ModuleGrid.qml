import QtQuick
import QtQuick.Layouts

Flow {
    id: grid
    property var modules: []
    spacing: 5

    Repeater {
        model: grid.modules
        delegate: Rectangle {
            required property var modelData
            width: 28
            height: 28
            radius: 6
            color: !modelData.active ? theme.surfaceAlt
                : modelData.quality > 0.75 ? theme.successSoft
                : modelData.quality > 0.4 ? theme.violetSoft
                : theme.surfaceAlt
            border.width: 1
            border.color: !modelData.active ? theme.line
                : modelData.quality > 0.75 ? theme.successBorder
                : modelData.quality > 0.4 ? theme.violetBorder
                : theme.warning

            Text {
                anchors.centerIn: parent
                text: modelData.module
                color: modelData.active ? theme.text : theme.textMuted
                font.pixelSize: 9
                font.weight: Font.Medium
            }
        }
    }
}
