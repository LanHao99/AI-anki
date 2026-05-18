
var configDefaults = {
    "dark_mode": false,   // 暗黑模式
    "show_deck": true,    // 显示牌组
    "show_tag": true,    // 显示标签
    "show_time": true,    // 显示用时
    "show_type": true,    // 显示题型
    "random_option": false,   // 随机选项
    "auto_flip": true,    // 自动翻转
    "statistics": true,    // 显示统计信息
    "play_sound": true,    // 播放音效
    "cloze_mode": false,   // 填空模式
    "show_source": true,   // 显示出处
};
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
    else if (configKey === "show_source") {
        if (isChecked) {
            document.getElementById("source_container").style.display = "flex";
        }

        else {
            document.getElementById("source_container").style.display = "none";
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
    if (localStorage.getItem("show_footer") == null) {
        localStorage.setItem("show_footer", true);
    }
    console.log("111", localStorage.getItem("show_footer"));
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

        console.log(configKey, checkbox.checked) // 添加事件监听器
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
