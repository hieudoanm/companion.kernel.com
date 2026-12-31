import QtQuick

Item {
    id: map
    property var modules: []
    property int selectedModule: -1
    property real tileSize: Math.max(10, Math.min(24, width / 13, height / 8))
    signal moduleSelected(int module)

    function qualityColor(quality, active) {
        if (!active) return theme.surfaceAlt
        if (quality > 0.75) return theme.successSoft
        if (quality > 0.4) return theme.warningSoft
        return theme.surfaceAlt
    }

    function qualityBorder(quality, active) {
        if (!active) return theme.line
        if (quality > 0.75) return theme.successBorder
        if (quality > 0.4) return theme.warningBorder
        return theme.warning
    }

    Canvas {
        id: outline
        anchors.fill: parent
        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()
        Connections {
            target: theme
            function onChanged() { outline.requestPaint() }
        }
        onPaint: {
            var ctx = getContext("2d")
            ctx.reset()
            ctx.clearRect(0, 0, width, height)
            var cx = width / 2
            var cy = height / 2
            var rx = width * 0.43
            var ry = height * 0.455
            ctx.strokeStyle = theme.chartLine
            ctx.lineWidth = 1.4
            ctx.beginPath()
            for (var i = 0; i <= 72; i++) {
                var angle = i / 72 * Math.PI * 2
                var x = cx + Math.cos(angle) * rx
                var y = cy + Math.sin(angle) * ry
                if (i === 0) ctx.moveTo(x, y)
                else ctx.lineTo(x, y)
            }
            ctx.closePath()
            ctx.stroke()
            ctx.globalAlpha = 0.55
            ctx.strokeStyle = theme.gridLine
            ctx.lineWidth = 1
            ctx.beginPath()
            ctx.moveTo(cx - rx, cy)
            ctx.lineTo(cx + rx, cy)
            ctx.moveTo(cx, cy - ry)
            ctx.lineTo(cx, cy + ry)
            ctx.stroke()
            ctx.globalAlpha = 1
        }
    }

    Text {
        visible: !map.modules || map.modules.length === 0
        anchors.centerIn: parent
        text: "No probe geometry yet"
        color: theme.textMuted
        font.pixelSize: 11
    }

    Repeater {
        model: map.modules
        delegate: Rectangle {
            required property var modelData
            width: map.tileSize
            height: map.tileSize
            radius: 7
            x: map.width * (0.5 + modelData.x * 0.385) - width / 2
            y: map.height * (0.5 - modelData.y * 0.405) - height / 2
            opacity: modelData.positioned ? 1.0 : 0.58
            color: map.qualityColor(modelData.quality, modelData.active)
            border.width: map.selectedModule === modelData.module ? 2 : 1
            border.color: map.selectedModule === modelData.module
                ? theme.accent
                : map.qualityBorder(modelData.quality, modelData.active)

            Text {
                anchors.centerIn: parent
                text: modelData.module
                color: modelData.active ? theme.text : theme.textMuted
                font.pixelSize: Math.max(7, map.tileSize * 0.36)
                font.weight: Font.Medium
            }
            MouseArea {
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: map.moduleSelected(modelData.module)
            }
        }
    }
}
