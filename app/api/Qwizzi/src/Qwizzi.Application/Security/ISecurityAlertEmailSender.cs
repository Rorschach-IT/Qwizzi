namespace Qwizzi.Application.Security;

public interface ISecurityAlertEmailSender
{
    Task<bool> SendAsync(string subject, string message, CancellationToken cancellationToken = default);
}
