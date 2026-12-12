"""One canonical buying guide. Filters are shared only on visitor request."""
PATH = "/chon-dam-theo-ngan-sach/"
PICKS = {
    "1732311029633746201": ("tiec", "Đầm dài lệch vai NV777", "Muốn để đường vai làm điểm nhấn? Buộc tóc thấp, bỏ qua vòng cổ và chọn khuyên tai nhỏ. Đo từ vai xuống gấu với đôi giày định mang, nhất là khi tiệc có cầu thang."),
    "1731650905373313760": ("choi", "Đầm ngắn cổ tròn MiSoul 377", "Đi cà phê rồi dạo phố, thử phối áo sơ mi khoác mở và giày đế thấp. So chiều dài với một chiếc váy ôm bạn đã ngồi thoải mái, vì váy ôm có thể co lên khi ngồi."),
    "1737280958503552290": ("choi tiec", "Maxi chấm bi cổ yếm V11", "Hợp khi bạn muốn để lộ vai nhưng vẫn thích chân váy xòe. Kiểm tra đường cổ và lưng trên ảnh shop trước khi chọn áo lót. Phối túi trơn cùng màu với chấm bi."),
    "1732148788829914206": ("tiec", "Váy ngắn hai dây B102", "Thích váy ngắn nhưng cần một lớp phủ vai lúc vào phòng lạnh? Xem kỹ phân loại có kèm choàng hay chỉ có váy. Thử đối chiếu cả vòng ngực và vị trí mút trước khi chọn cỡ."),
    "1736642498967340286": ("choi tiec", "Maxi chấm bi cổ V tay phồng", "Nếu thích chấm bi nhưng muốn che bắp tay, so mẫu này với V11. Kiểm tra vòng cửa tay và độ sâu cổ V. Chọn dây chuyền mảnh để phần cổ thoáng hơn."),
}
TITLE = "Chọn đầm đi chơi, dự tiệc theo ngân sách"
DESC = "Lọc đầm theo dịp và mức chi 150.000, 200.000 hoặc 250.000 đồng. So dáng dài, dáng ngắn, kiểu cổ và những số đo cần hỏi shop."

def picks(available):
    return sorted([available[k] for k in PICKS if k in available and (available[k].get("price_vnd") or 0) > 0],
                  key=lambda r: r["price_vnd"])

def render(rows, path, image, price, disclosure):
    body = f"""<article class="frame section prose"><h1>{TITLE}</h1>
<p>Đi tiệc tối hay hẹn cà phê? Chọn mức chi cho riêng chiếc đầm, chưa gồm phí giao hàng. Giá tham khảo có thể thay đổi theo phân loại trên TikTok Shop.</p>
<p>{disclosure}</p>
<div id="dress-options" hidden>
<p><label>Dịp mặc <select class="secondary" id="occasion"><option value="">Tất cả</option><option value="choi">Đi chơi</option><option value="tiec">Dự tiệc</option></select></label>
<label>Mức tối đa <select class="secondary" id="budget"><option value="">Không giới hạn</option><option value="150000">150.000 ₫</option><option value="200000">200.000 ₫</option><option value="250000">250.000 ₫</option></select></label></p>
<p><button id="send-edit" class="secondary" hidden>Gửi lựa chọn cho bạn thân</button> <span id="send-msg" role="status"></span></p>
<p role="status" id="count"></p></div>"""
    for i, row in enumerate(rows):
        event, name, advice = PICKS[row["id"]]
        pic = image(row["images"][0]["src"], name, 'style="width:100%;height:auto;border-radius:12px" ' + ('loading="lazy"' if i else 'fetchpriority="high"'))
        body += f"""<section data-pick="{event}" data-cost="{row['price_vnd']}" style="display:grid;grid-template-columns:36% 1fr;gap:1rem;margin:1.6rem 0">
<a href="{path(row)}">{pic}</a><div><h2 style="margin:0;font-size:1.15rem">{name}</h2>
{price(row)}<p>{advice}</p><p><a class="see-all" href="{path(row)}">Xem ảnh và giá của mẫu này</a></p></div></section>"""
    return body + """<h2>Hỏi shop trước khi đặt</h2>
<p>“Mình định mang giày cao … cm, chiều dài váy từ vai đến gấu mong muốn là … cm. Shop cho mình xin chiều dài thực tế và số đo eo của size … được không?”</p>
<p>Nếu cần mặc đúng ngày, kiểm tra ngày giao dự kiến theo địa chỉ của bạn trước khi thanh toán.</p></article>
<script>
(() => {
  const byId = id => document.getElementById(id);
  const occasion = byId('occasion'), budget = byId('budget'), share = byId('send-edit');
  const args = new URLSearchParams(location.search);
  function filter() {
    let count = 0;
    for (const item of document.querySelectorAll('[data-pick]')) {
      item.hidden = !item.dataset.pick.includes(occasion.value) || (!!budget.value && +item.dataset.cost > +budget.value);
      if (!item.hidden) count++;
    }
    byId('count').textContent = count ? count + ' mẫu phù hợp' : 'Chưa có mẫu phù hợp. Thử đổi dịp hoặc tăng mức chi.';
    byId('send-msg').textContent = '';
    share.hidden = !count || !(navigator.share || navigator.clipboard);
  }
  for (const el of [occasion,budget]) {
    if ([...el.options].some(o=>o.value===args.get(el.id))) el.value=args.get(el.id);
    el.addEventListener('change',filter);
  }
  share.addEventListener('click',async()=>{
    const u = new URL(location.pathname,location.origin);
    u.search = new URLSearchParams({occasion:occasion.value,budget:budget.value,utm_source:'friend',utm_medium:'share',utm_campaign:'dress_edit'});
    try {
      if (navigator.share) await navigator.share({title:document.title,url:u.href});
      else { await navigator.clipboard.writeText(u.href); byId('send-msg').textContent='Đã sao chép liên kết.'; }
    } catch (err) { if (err.name!=='AbortError') byId('send-msg').textContent=u.href; }
  });
  byId('dress-options').hidden=false;
  filter();
})();
</script>"""
