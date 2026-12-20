import QtQuick
import Quickshell
import Quickshell.Io
import qs.Services

Item {
    id: root

    property var pluginService: null
    property string trigger: "?"
    property string lastQuery: ""
    property string aiAnswer: ""
    property var searchHits: []

    signal itemsChanged()

    Process {
        id: assistProc
        running: false
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const parsed = JSON.parse(this.text)
                    root.aiAnswer = parsed.answer || ""
                    root.searchHits = parsed.related || []
                } catch (e) {
                    root.aiAnswer = this.text.trim()
                }
                root.itemsChanged()
            }
        }
    }

    Component.onCompleted: {
        if (pluginService) {
            trigger = pluginService.loadPluginData("beonuxAI", "trigger", "?")
        }
    }

    function queryAssistant(q) {
        if (!q || q === root.lastQuery) return
        root.lastQuery = q
        assistProc.command = ["beonux-assist", "ask", "--json", q]
        assistProc.running = true
    }

    function getItems(query) {
        const q = (query || "").trim()
        const items = []

        // Inline calculator for expressions like "= 24 * 60"
        if (q.startsWith("=") && q.length > 1) {
            const expr = q.slice(1).trim()
            if (/^[0-9+\-*/().\s%]+$/.test(expr)) {
                try {
                    const val = Function('"use strict"; return (' + expr + ')')()
                    items.push({
                        name: String(val),
                        icon: "material:calculate",
                        comment: "Result of " + expr + " (select to copy)",
                        action: "copy:" + String(val),
                        categories: ["Beonux AI"]
                    })
                } catch (e) {}
            }
        }

        // Natural-language system controls
        const ql = q.toLowerCase()
        if (!q || ql.includes("dark") || ql.includes("theme") || ql.includes("dusk")) {
            items.push({
                name: "Switch to Dusk (Dark Mode)",
                icon: "material:dark_mode",
                comment: "Apply Beonux Dusk palette across shell and apps",
                action: "exec:dms ipc call theme dark",
                categories: ["Beonux AI"]
            })
        }
        if (!q || ql.includes("light") || ql.includes("porcelain") || ql.includes("theme")) {
            items.push({
                name: "Switch to Porcelain (Light Mode)",
                icon: "material:light_mode",
                comment: "Apply Beonux Porcelain palette across shell and apps",
                action: "exec:dms ipc call theme light",
                categories: ["Beonux AI"]
            })
        }
        if (!q || ql.includes("squad") || ql.includes("agent") || ql.includes("tmux") || ql.includes("code")) {
            items.push({
                name: "Open Claude Squad (Multi-Agent TUI)",
                icon: "material:terminal",
                comment: "Orchestrate parallel AI coding sessions with tmux & git worktree",
                action: "exec:kitty -e cs",
                categories: ["Beonux AI"]
            })
        }
        if (!q || ql.includes("setup") || ql.includes("model") || ql.includes("qwen") || ql.includes("download")) {
            items.push({
                name: "Setup Offline AI Model (Qwen 2.5 1.5B)",
                icon: "material:download",
                comment: "Download SHA-256 verified GGUF and start beonux-ai.service",
                action: "exec:kitty -e sh -lc 'beonux-assist setup; echo \"\"; read -r _'",
                categories: ["Beonux AI"]
            })
        }
        if (!q || ql.includes("status") || ql.includes("verity") || ql.includes("update")) {
            items.push({
                name: "Open Terminal: beonux-ctl status",
                icon: "material:verified_user",
                comment: "Verify A/B slot, dm-verity, and zero listening ports",
                action: "exec:kitty -e sh -lc 'beonux-ctl status; read -r _'",
                categories: ["Beonux AI"]
            })
        }

        if (q.length >= 2 && !q.startsWith("=")) {
            queryAssistant(q)
            if (root.aiAnswer) {
                items.unshift({
                    name: root.aiAnswer,
                    icon: "material:auto_awesome",
                    comment: "Offline Beonux Assistant (select to copy)",
                    action: "copy:" + root.aiAnswer,
                    categories: ["Beonux AI"]
                })
            }
            for (const hit of root.searchHits) {
                items.push({
                    name: hit.title || "",
                    icon: hit.kind === "app" ? "material:apps" : "material:description",
                    comment: hit.path || ("[" + (hit.kind || "item") + "]"),
                    action: hit.path ? ("exec:xdg-open '" + hit.path.replace(/'/g, "'\\''") + "'") : ("copy:" + (hit.title || "")),
                    categories: ["System Search"]
                })
            }
        }
        return items
    }

    function executeItem(item) {
        if (!item || !item.action) return
        if (item.action.startsWith("copy:")) {
            Quickshell.execDetached(["wl-copy", item.action.slice(5)])
            ToastService.showInfo("Copied to clipboard")
        } else if (item.action.startsWith("exec:")) {
            Quickshell.execDetached(["sh", "-lc", item.action.slice(5)])
        }
    }
}
