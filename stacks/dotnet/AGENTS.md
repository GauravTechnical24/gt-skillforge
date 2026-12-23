# AGENTS.md (.NET and C#)
Stack: .NET 10 LTS or .NET 11 · C# 14/15 · ASP.NET Core · EF Core
Commands: `dotnet format --verify-no-changes` · `dotnet build -warnaserror` · `dotnet test`
Rules: nullable reference types on; async all the way (no `.Result`/`.Wait()`); DI everywhere, no service locator; `CancellationToken` through the stack; secrets via user-secrets or a vault, not appsettings; .NET 8 and 9 are out of support.
Skills to use: csharp-modern, aspnet-core, efcore, dotnet-testing.
