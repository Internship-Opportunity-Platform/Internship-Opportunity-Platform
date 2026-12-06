<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;

class Company extends Model
{
    use HasFactory;

    protected $fillable = [
        'name',
        'email',
        'password',
        'phone',
        'description',
    ];

    protected $hidden = [
        'password',
    ];

    public function internships()
    {
        return $this->hasMany(Internship::class);
    }
}