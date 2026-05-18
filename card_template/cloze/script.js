// 定义配置项的默认值，方便管理

var configDefaults = {
    "dark_mode": false,
    "show_deck": true,
    "show_tag": true,
    "show_time": true,
};

// 监听器用于处理所有复选框的变更
function handleCheckboxChange(event) {
    console.log(event);
    const checkbox = event.target;
    const configKey = checkbox.dataset.configKey;
    const isChecked = checkbox.checked;
    localStorage.setItem(configKey, isChecked.toString());

    console.log({
        configKey, isChecked
    });

    if (configKey === "dark_mode") {
        console.log("dark mode");
        let ele = document.querySelector("html");

        if (isChecked) {
            ele.setAttribute("data-theme", "dark");
        }

        else {
            ele.setAttribute("data-theme", "light");
        }
    }

    else if (configKey === "show_deck") {

        if (isChecked) {
            document.getElementById("deck_container").style.display = "flex";
            document.getElementById("deck_container_fallback").style.display = "none";
        }

        else {
            document.getElementById("deck_container").style.display = "none";
            document.getElementById("deck_container_fallback").style.display = "flex";
        }
    }

    else if (configKey === "show_tag") {
        if (isChecked) {
            document.getElementById("tag_container").style.display = "flex";
        }

        else {
            document.getElementById("tag_container").style.display = "none";
        }
    }

    else if (configKey === "show_time") {
        if (isChecked) {
            document.getElementById("time_container").style.display = "flex";
        }

        else {
            document.getElementById("time_container").style.display = "none";
        }
    }
}

function checkAndSetTheme() {
    if (localStorage.getItem("dark_mode") === "false" || localStorage.getItem("dark_mode") === "true") {
        return;
    }

    const htmlElement = document.querySelector("html");
    const bodyElement = document.querySelector("body");

    if (!htmlElement || !bodyElement) {
        console.error("HTML or Body element not found!");
        return;
    }

    const nightModeClasses = ["night-mode",
        "night_mode",
        "nightMode"];

    // 检查 html 元素
    const isHtmlNightMode = nightModeClasses.some(className => htmlElement.classList.contains(className));

    // 检查 body 元素
    const isBodyNightMode = nightModeClasses.some(className => bodyElement.classList.contains(className));

    // 如果 html 或 body 中任何一个包含了夜间模式类，则认为是夜间模式
    const isDarkMode = isHtmlNightMode || isBodyNightMode;

    if (isDarkMode) {
        console.log("dark");
        htmlElement.setAttribute("data-theme", "dark");
        localStorage.setItem("dark_mode", true);
    }

    else {
        console.log("light");
        htmlElement.setAttribute("data-theme", "light");
        localStorage.setItem("dark_mode", false);
    }
}

// 初始化配置
function initializeConfig() {
    checkAndSetTheme();
    const configCheckboxes = document.querySelectorAll('input[type="checkbox"][role="switch"][data-config-key]');

    configCheckboxes.forEach(checkbox => {
        const configKey = checkbox.dataset.configKey;
        let storedValue = localStorage.getItem(configKey);
        // 根据不同的配置项，解析 localStorage 中的值
        if (storedValue === null) {
            // 如果 localStorage 中没有该项，使用默认值
            checkbox.checked = configDefaults[configKey];
            localStorage.setItem(configKey, configDefaults[configKey]);
        }

        else {
            checkbox.checked = storedValue === "true";
        }
        console.log(configKey, checkbox.checked)

        // 添加事件监听器
        checkbox.addEventListener("change", handleCheckboxChange);

        if (configKey === "show_deck") {
            if (checkbox.checked) {
                document.getElementById("deck_container").style.display = "flex";
            }

            else {
                document.getElementById("deck_container").style.display = "none";
            }
        }

        else if (configKey === "show_tag") {
            if (checkbox.checked) {
                document.getElementById("tag_container").style.display = "flex";
            }

            else {
                document.getElementById("tag_container").style.display = "none";
            }
        }

        else if (configKey === "show_time") {
            if (checkbox.checked) {
                let interval_id = Number.parseInt(localStorage.getItem("timer_interval") || "0");

                if (interval_id > 0) {
                    clearInterval(interval_id);
                }

                document.getElementById("time_container").style.display = "flex";
            }

            else {
                document.getElementById("time_container").style.display = "none";
            }
        }
    });

    // 绑定关闭按钮事件
    const closeBtn = document.getElementById("close-config-btn");

    if (closeBtn) {
        closeBtn.addEventListener("click", () => {
            const dialog = document.getElementById("config-dialog");

            if (dialog) {
                dialog.close();
            }
        });
    }
}


function toggleConfig() {
    console.log("toggleConfig");
    const configDialog = document.getElementById('config-dialog');

    if (configDialog.open) {
        configDialog.close();
    }

    else {
        configDialog.showModal();
    }
}

</script >
    <script>
        var cloze_regex = /\[\[c(\d+)::(.*?)\]\]/gm;

        function free_guess_init() {
            let matches;
        let last_pos = 0;
        let final_html_content = "";
        const targetDiv = document.querySelector("#qa");
        const text = targetDiv.innerHTML;
        while ((matches = cloze_regex.exec(text)) !== null) {
            let index = matches[1];
        let content = matches[2];
        let start = matches.index;
        let end = start + matches[0].length;
            if (start >= last_pos) {
            let pos = Math.max(0, last_pos - 1);
        final_html_content += `${text.slice(pos, start)}`
            }
        let cloze_id = `c${index}`;
        let span = document.createElement("span");
        span.setAttribute("cloze_id", cloze_id);
        span.innerHTML = content;
        span.className = "cloze activated";
        final_html_content += span.outerHTML;
        last_pos = end + 1;
        }
        if (text.length >= last_pos) {
            let pos = Math.max(0, last_pos - 1);
        final_html_content += `${text.slice(pos, text.length)}`
        }
        targetDiv.innerHTML = final_html_content;
        document.querySelectorAll(".cloze").forEach(ele => {
            let cloze_id = ele.getAttribute("cloze_id");
            ele.onclick = () => {
            [].forEach.call(targetDiv.querySelectorAll(`span[cloze_id=${cloze_id}]`), (ele) => {
                ele.classList.toggle("activated");
            })
        }
        });
    }

    </script>
