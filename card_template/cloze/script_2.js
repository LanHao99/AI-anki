var cloze_regex = /\[\[c(\d+)::(.*?)\]\]/gm;

function free_guess_init() {
    let matches;
    let last_pos = 0;
    let final_html_content = "";
    const targetDiv = document.querySelector("#qa");
    const text = targetDiv.innerHTML;
    cloze_regex.lastIndex = 0;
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
