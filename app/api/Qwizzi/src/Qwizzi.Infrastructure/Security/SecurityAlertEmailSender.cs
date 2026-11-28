using System.Net;
using System.Net.Mail;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.Logging;
using Qwizzi.Application.Security;

namespace Qwizzi.Infrastructure.Security;

public sealed class SecurityAlertEmailSender(
    IConfiguration configuration,
    ILogger<SecurityAlertEmailSender> logger) : ISecurityAlertEmailSender
{
    private const string Recipient = "security.alerts.qwizzi@gmail.com";
    private const string Prefix = "SecurityAlerts:Email:";

    public async Task<bool> SendAsync(
        string subject,
        string message,
        CancellationToken cancellationToken = default)
    {
        var host = configuration[$"{Prefix}SmtpHost"];
        var portValue = configuration[$"{Prefix}SmtpPort"];
        var username = configuration[$"{Prefix}Username"];
        var password = configuration[$"{Prefix}Password"];
        var from = configuration[$"{Prefix}From"];

        if (string.IsNullOrWhiteSpace(host)
            || !int.TryParse(portValue, out var port)
            || string.IsNullOrWhiteSpace(username)
            || string.IsNullOrWhiteSpace(password)
            || string.IsNullOrWhiteSpace(from))
        {
            logger.LogError(
                "Security alert email was not sent: configure {ConfigurationPrefix}SmtpHost, SmtpPort, Username, Password and From.",
                Prefix);
            return false;
        }

        try
        {
            using var mail = new MailMessage(from, Recipient, subject, message);
            using var client = new SmtpClient(host, port)
            {
                EnableSsl = true,
                Timeout = 10_000,
                Credentials = new NetworkCredential(username, password)
            };
            await client.SendMailAsync(mail, cancellationToken);
            return true;
        }
        catch (SmtpException exception)
        {
            logger.LogError(exception, "Sending a security alert email to {Recipient} failed.", Recipient);
            return false;
        }
        catch (FormatException exception)
        {
            logger.LogError(exception, "Security alert email configuration contains an invalid email address.");
            return false;
        }
    }
}
