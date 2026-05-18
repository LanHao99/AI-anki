<script>
    // 定义配置项的默认值，方便管理
    var configDefaults = {
        "dark_mode": false,
        "show_deck": true,
        "show_tag": true,
        "show_source": true,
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

        const nightModeClasses = ["night-mode", "night_mode", "nightMode"];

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

            console.log({
                configKey
            });

            // 根据不同的配置项，解析 localStorage 中的值
            if (storedValue === null) {
                // 如果 localStorage 中没有该项，使用默认值
                checkbox.checked = configDefaults[configKey];
                localStorage.setItem(configKey, configDefaults[configKey]);
            }

            else {
                checkbox.checked = storedValue === "true";
            }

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

</script>
<script>
    var show_all_clips_flag = true;
    function initializeFreeGuess() {
        const targetDiv = document.querySelector("#qa");

        if (!targetDiv) {
            return;
        }

        const clozeRegex = /\[\[c(\d+)::(.*?)\]\]/gm;
        const text = targetDiv.innerHTML;
        let final_html_content = "";
        let last_pos = 0;
        let hasCloze = false;
        let matches;

        while ((matches = clozeRegex.exec(text)) !== null) {
            console.log(matches);
            hasCloze = true;
            let [fullMatch,
                index,
                content] = matches;
            let start = matches.index;

            // Append text before the cloze
            final_html_content += text.slice(last_pos, start);

            // Create and append the cloze span
            let clozeId = `c${index}`;

            final_html_content += `<span class="cloze activated" cloze_id="${clozeId}" onclick="toggleClip(this)">${content}</span>`;
            last_pos = start + fullMatch.length;
        }

        // Append remaining text after the last cloze
        final_html_content += text.slice(last_pos);

        if (hasCloze) {
            targetDiv.innerHTML = final_html_content;
            const showAllContainer = document.getElementById("show_all_container");

            if (showAllContainer) {
                showAllContainer.style.display = "block";
            }
        }
    }

    function toggleClip(element) {
        // Find all clips with the same cloze_id and toggle them
        const clozeId = element.getAttribute("cloze_id");

        if (clozeId) {
            document.querySelectorAll(`span[cloze_id="${clozeId}"]`).forEach(el => {
                el.classList.toggle("activated");
            });
        }
    }

    function toggleAllClips() {
        const allClips = document.querySelectorAll("span.cloze");

        allClips.forEach(clip => {
            if (show_all_clips_flag) {
                // If showing all, remove 'activated' class to reveal text
                clip.classList.remove("activated");
            }

            else {
                // If hiding all, add 'activated' class to hide text
                clip.classList.add("activated");
            }
        });
        // Flip the flag for the next click
        show_all_clips_flag = !show_all_clips_flag;
    }


</script>
