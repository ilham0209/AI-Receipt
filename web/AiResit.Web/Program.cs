using AiResit.Web.Components;
using AiResit.Web.Services;
using AiResit.Web.Data;
using Microsoft.AspNetCore.Localization;
using Microsoft.EntityFrameworkCore;

var builder = WebApplication.CreateBuilder(args);

// Add services to the container.
builder.Services.AddRazorComponents()
    .AddInteractiveServerComponents();

builder.Services.AddHttpClient<ReceiptAiClient>(client =>
{
    client.BaseAddress = new Uri("http://127.0.0.1:8000/");
    client.Timeout = TimeSpan.FromMinutes(5);
});

builder.Services.AddDbContextFactory<AppDbContext>(options =>
    options.UseSqlServer(builder.Configuration.GetConnectionString("Default")));

builder.Services.AddScoped<ReceiptService>();

// Bahasa Melayu ialah default. Hanya cookie boleh menukarnya, bukan tetapan bahasa pelayar
string[] bahasa = ["ms-MY", "en"];
builder.Services.AddLocalization(options => options.ResourcesPath = "Resources");
builder.Services.Configure<RequestLocalizationOptions>(options =>
{
    options.SetDefaultCulture(bahasa[0]).AddSupportedCultures(bahasa).AddSupportedUICultures(bahasa);
    options.RequestCultureProviders = [new CookieRequestCultureProvider()];
});

var app = builder.Build();

// Configure the HTTP request pipeline.
if (!app.Environment.IsDevelopment())
{
    app.UseExceptionHandler("/Error", createScopeForErrors: true);
    // The default HSTS value is 30 days. You may want to change this for production scenarios, see https://aka.ms/aspnetcore-hsts.
    app.UseHsts();
}
app.UseStatusCodePagesWithReExecute("/not-found", createScopeForStatusCodePages: true);
app.UseHttpsRedirection();
app.UseRequestLocalization();

app.UseAntiforgery();

// Simpan pilihan bahasa dalam cookie, kemudian kembali ke halaman yang sama
app.MapGet("/bahasa/{kod}", (string kod, string? balik, HttpContext context) =>
{
    if (!bahasa.Contains(kod)) return Results.NotFound();

    context.Response.Cookies.Append(
        CookieRequestCultureProvider.DefaultCookieName,
        CookieRequestCultureProvider.MakeCookieValue(new RequestCulture(kod)),
        new CookieOptions { MaxAge = TimeSpan.FromDays(365), IsEssential = true, HttpOnly = true, SameSite = SameSiteMode.Lax });

    // Alamat dalam laman ini sahaja, supaya pautan tidak boleh menghantar pengguna ke laman lain
    var tujuan = "/" + balik;
    return Results.LocalRedirect(Uri.IsWellFormedUriString(tujuan, UriKind.Relative) && !tujuan.StartsWith("//") && !tujuan.StartsWith("/\\") ? tujuan : "/");
});

app.MapStaticAssets();
app.MapRazorComponents<App>()
    .AddInteractiveServerRenderMode();

app.Run();
