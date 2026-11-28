using System.ComponentModel.DataAnnotations;

namespace Qwizzi.Application.Authentication.DTOs;

public sealed class ChangeUserRoleRequestDto
{
    [Required, MaxLength(30)]
    public string Role { get; init; } = string.Empty;
}

public sealed record AdminRoleChangeResult(AdminUserDto User, string PreviousRole, bool Changed);
